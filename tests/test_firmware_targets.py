import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from flask import Flask

from pinballctl.webapp.modules.esplink import api as esplink
from pinballctl.webapp.modules.firmware import api as firmware


class FirmwareTargetsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        app = Flask(__name__, instance_path=directory.name)
        app.register_blueprint(firmware.api_bp, url_prefix="/api/firmware")
        app.register_blueprint(esplink.api_bp, url_prefix="/esplink/api")
        self.client = app.test_client()
        self.bin_dir = Path(directory.name) / "firmware"
        self.bin_dir.mkdir()
        self.entries = [
            {"version": "v1.0.0", "filename": "s3.bin"},
            {
                "version": "v1.0.0",
                "target": "esp32",
                "filename": "esp32.bin",
                "partitions": "partitions.bin",
                "bootloader": "bootloader.bin",
                "boot_app0": "boot-app0.bin",
            },
        ]
        manifest = {"latest": "v1.0.0", "versions": self.entries}
        (self.bin_dir / "versions.json").write_text(json.dumps(manifest))
        for name in ("esp32.bin", "partitions.bin", "bootloader.bin", "boot-app0.bin", "s3.bin"):
            (self.bin_dir / name).write_bytes(b"test asset")
        instance = patch.object(esplink, "_instance_bin_dir", return_value=self.bin_dir)
        instance.start()
        self.addCleanup(instance.stop)

    def test_lists_both_targets_and_deletes_only_selected_package(self):
        versions = self.client.get("/api/firmware/versions").json["versions"]
        self.assertEqual([entry["target"] for entry in versions], ["esp32s3", "esp32"])
        self.assertEqual(versions[1]["boot_app0"], "boot-app0.bin")

        response = self.client.post("/api/firmware/delete", json={"version": "v1.0.0", "target": "esp32"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue((self.bin_dir / "s3.bin").is_file())
        self.assertFalse((self.bin_dir / "esp32.bin").exists())
        self.assertFalse((self.bin_dir / "boot-app0.bin").exists())
        versions = self.client.get("/api/firmware/versions").json["versions"]
        self.assertEqual([entry["target"] for entry in versions], ["esp32s3"])

    def apply(self, detected, target="esp32"):
        result = SimpleNamespace(returncode=0, stdout=f"Detecting chip type... {detected}\n", stderr="")
        with (
            patch.object(esplink, "_esptool_cmd", return_value=["esptool"]),
            patch.object(esplink, "shared_flash_begin", return_value={}),
            patch.object(esplink, "shared_flash_end", return_value={}),
            patch.object(esplink.time, "sleep"),
            patch.object(esplink.subprocess, "run", return_value=result) as probe,
            patch.object(esplink, "_stream_proc_lines", return_value=iter(["[exit] 0"])) as write,
        ):
            response = self.client.post(
                "/esplink/api/devices/dev/ttyUSB0/upload",
                json={"version": "v1.0.0", "target": target},
                buffered=True,
            )
            self.assertIn("flash_id", probe.call_args.args[0])
            return response.get_data(as_text=True), write

    def test_wrong_chip_is_rejected_before_writing(self):
        log, write = self.apply("ESP32-S3")
        self.assertIn("Detected ESP32-S3; selected firmware requires ESP32 (WROOM-32)", log)
        write.assert_not_called()

    def test_classic_target_uses_its_package_and_boot_addresses(self):
        log, write = self.apply("ESP32")
        self.assertIn("data: done", log)
        command = write.call_args.args[0]
        self.assertEqual(command[command.index("--chip") + 1], "esp32")
        for address, name in (
            ("0x1000", "bootloader.bin"),
            ("0x8000", "partitions.bin"),
            ("0xe000", "boot-app0.bin"),
            ("0x10000", "esp32.bin"),
        ):
            self.assertEqual(command[command.index(address) + 1], str(self.bin_dir / name))

    def test_legacy_s3_entry_uses_original_target(self):
        self.assertEqual(esplink._resolve_local_entry("v1.0.0")["filename"], "s3.bin")
