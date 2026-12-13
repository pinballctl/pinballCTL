import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from flask import Flask

from pinballctl.webapp import firmware_sources
from pinballctl.webapp.modules.esplink import api as esplink
from pinballctl.webapp.modules.firmware import api as firmware


def response(data):
    return io.BytesIO(json.dumps(data).encode())


class FirmwareSourcesTests(unittest.TestCase):
    def test_macos_uses_environment_proxies_without_native_lookup(self):
        with (
            patch.object(firmware_sources.sys, "platform", "darwin"),
            patch.object(firmware_sources, "getproxies_environment", return_value={}),
            patch.object(firmware_sources, "ProxyHandler") as proxy_handler,
            patch.object(firmware_sources, "build_opener") as build_opener,
            patch.object(firmware_sources, "urlopen") as urlopen,
        ):
            firmware_sources.open_firmware_url("https://example.com/versions.json", timeout=10)
        proxy_handler.assert_called_once_with({})
        build_opener.return_value.open.assert_called_once()
        urlopen.assert_not_called()

    def test_github_catalog_skips_prereleases_and_resolves_relative_assets(self):
        manifest_url = "https://github.com/pinballctl/pinballctl/releases/download/v1.0.0/versions.json"
        releases = [
            {"prerelease": True, "assets": [{"name": "versions.json", "browser_download_url": "https://example.com/"}]},
            {"assets": []},
            {"assets": [{"name": "versions.json", "browser_download_url": manifest_url}]},
        ]
        entries = [
            {"version": "v1.0.0", "filename": "s3.bin"},
            {"version": "v1.0.0", "filename": "esp32.bin", "target": "esp32", "boot_app0": "ota.bin"},
        ]
        opener = Mock(side_effect=[response(releases), response({"versions": entries})])
        with patch.object(firmware_sources, "open_firmware_url", opener):
            manifest = firmware_sources.published_manifest()
        self.assertEqual(opener.call_args_list[0].args[0], firmware_sources.GITHUB_RELEASES_URL)
        self.assertEqual(opener.call_args_list[1].args[0], manifest_url)
        s3, classic = manifest["versions"]
        self.assertEqual(s3["target"], "esp32s3")
        self.assertEqual(classic["target"], "esp32")
        self.assertEqual(classic["boot_app0"], "ota.bin")
        self.assertEqual(classic["download_url"], manifest_url.replace("versions.json", "esp32.bin"))

    def test_external_firmware_request_has_no_app_credentials(self):
        app = Flask(__name__)
        with app.test_request_context("/", headers={"Authorization": "Basic test", "Cookie": "session=test"}):
            with patch.object(esplink, "open_firmware_url") as fetch:
                esplink._open_with_forwarded_auth("https://example.com/versions.json")
        self.assertEqual(fetch.call_args.args[2], {})


class FirmwareCatalogTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dist = Path(directory.name) / "dist"
        self.dist.mkdir()
        self.app = Flask(__name__, instance_path=directory.name)
        self.app.register_blueprint(firmware.api_bp, url_prefix="/api/firmware")
        self.client = self.app.test_client()
        self.enterContext(patch.object(firmware, "_firmware_dir_remote", return_value=self.dist))
        self.enterContext(patch.dict(firmware.os.environ, {"PINBALLCTL_REMOTE_FIRMWARE_URL": ""}))

    def test_remote_catalog_uses_local_build_before_github(self):
        manifest = {"versions": [{"version": "v1.0.0", "filename": "firmware.bin"}]}
        (self.dist / "versions.json").write_text(json.dumps(manifest))
        (self.dist / "firmware.bin").touch()
        with patch.object(firmware, "published_manifest") as github:
            result = self.client.get("/api/firmware/versions/remote")
        self.assertEqual(result.json["source"], "Local builds")
        self.assertEqual(result.json["versions"][0]["target"], "esp32s3")
        github.assert_not_called()

    def test_empty_catalog_replaces_legacy_loopback_source_with_github(self):
        self.app.config["REMOTE_FIRMWARE_URL"] = "http://127.0.0.1:8888/api/firmware/versions"
        with patch.object(firmware, "published_manifest", return_value={"versions": []}) as github:
            result = self.client.get("/api/firmware/versions/remote")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json["source"], "GitHub Releases")
        github.assert_called_once_with()

    def test_published_source_reports_fetch_failure(self):
        self.app.config["REMOTE_FIRMWARE_URL"] = "https://example.com/versions.json"
        with patch.object(firmware, "read_manifest", side_effect=OSError) as fetch:
            result = self.client.get("/api/firmware/versions/remote?published=1")
        self.assertEqual(result.status_code, 502)
        fetch.assert_called_once_with("https://example.com/versions.json")
