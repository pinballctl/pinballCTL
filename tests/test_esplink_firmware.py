import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from flask import Flask

from pinballctl.webapp.modules.esplink import api as esplink
from pinballctl.webapp.modules.firmware import api as firmware


class Esp32S3FirmwareTests(unittest.TestCase):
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
            {"version": "v2.0.0", "target": "esp32", "filename": "older-chip.bin"},
            {"version": "v1.0.0", "target": "esp32", "filename": "older-chip.bin"},
            {
                "version": "v1.0.0",
                "filename": "s3.bin",
                "partitions": "partitions.bin",
                "bootloader": "bootloader.bin",
                "boot_app0": "boot-app0.bin",
            },
        ]
        manifest = {"latest": "v2.0.0", "versions": self.entries}
        (self.bin_dir / "versions.json").write_text(json.dumps(manifest))
        for name in ("older-chip.bin", "partitions.bin", "bootloader.bin", "boot-app0.bin", "s3.bin"):
            (self.bin_dir / name).write_bytes(b"test asset")
        instance = patch.object(esplink, "_instance_bin_dir", return_value=self.bin_dir)
        instance.start()
        self.addCleanup(instance.stop)

    def test_catalog_excludes_unsupported_packages_and_repairs_latest_for_display(self):
        catalog = self.client.get("/api/firmware/versions").json
        self.assertEqual(catalog["latest"], "v1.0.0")
        self.assertEqual([entry["filename"] for entry in catalog["versions"]], ["s3.bin"])
        self.assertNotIn("target", catalog["versions"][0])
        self.assertIsNone(esplink._resolve_local_entry("v2.0.0"))
        self.assertEqual(esplink._resolve_local_entry("v1.0.0")["filename"], "s3.bin")

        deleted = self.client.post("/api/firmware/delete", json={"version": "v1.0.0"})
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse((self.bin_dir / "s3.bin").exists())
        self.assertTrue((self.bin_dir / "older-chip.bin").is_file())

    def test_download_keeps_ota_data_and_rejects_unsupported_packages(self):
        endpoint = "/esplink/api/versions/download"
        with patch.object(esplink, "_download_asset_to_file") as download:
            rejected = self.client.post(endpoint, json={"entry": self.entries[0]})
            self.assertEqual(rejected.status_code, 400)
            download.assert_not_called()

        entry = {**self.entries[-1], "download_url": "https://example.com/s3.bin"}
        def save_asset(url, path, checksum=None):
            path.write_bytes(b"downloaded asset")

        with patch.object(esplink, "_download_asset_to_file", side_effect=save_asset) as download:
            result = self.client.post(endpoint, json={"entry": entry})
        self.assertEqual(result.status_code, 200)
        self.assertIn("https://example.com/boot-app0.bin", [call.args[0] for call in download.call_args_list])
        self.assertEqual(esplink._resolve_local_entry("v1.0.0")["boot_app0"], "boot-app0.bin")

    def apply(self, *, probe_status=0, probe_message=""):
        result = SimpleNamespace(returncode=probe_status, stdout=probe_message, stderr="")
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
                json={"version": "v1.0.0"},
                buffered=True,
            )
            command = probe.call_args.args[0]
            self.assertIn("flash_id", command)
            self.assertEqual(command[command.index("--chip") + 1], "esp32s3")
            return response.get_data(as_text=True), write

    def test_wrong_chip_is_rejected_before_writing(self):
        log, write = self.apply(probe_status=2, probe_message="Wrong chip argument")
        self.assertIn("Wrong chip argument", log)
        write.assert_not_called()

    def test_s3_firmware_uses_fixed_boot_addresses(self):
        log, write = self.apply()
        self.assertIn("data: done", log)
        command = write.call_args.args[0]
        self.assertEqual(command[command.index("--chip") + 1], "esp32s3")
        for address, name in (
            ("0x0000", "bootloader.bin"),
            ("0x8000", "partitions.bin"),
            ("0xe000", "boot-app0.bin"),
            ("0x10000", "s3.bin"),
        ):
            self.assertEqual(command[command.index(address) + 1], str(self.bin_dir / name))
