"""HTTP access and published catalogs for the firmware library."""

import json
import sys
from urllib.parse import urljoin, urlsplit
from urllib.request import ProxyHandler, Request, build_opener, getproxies_environment, urlopen

GITHUB_RELEASES_URL = "https://api.github.com/repos/pinballctl/pinballctl/releases?per_page=20"


def is_s3_package(entry: dict) -> bool:
    """Ignore alternate-chip packages from older mixed catalogs."""
    return isinstance(entry, dict) and (entry.get("target") or "esp32s3") == "esp32s3"


def catalog_latest(latest, versions: list):
    if any(entry.get("version") == latest for entry in versions):
        return latest
    return versions[0].get("version") if versions else None


def open_firmware_url(url: str, timeout: float, headers: dict | None = None):
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError("Firmware sources must use HTTP or HTTPS")
    request = Request(url, headers={"User-Agent": "pinballctl-firmware", "Accept": "application/json, */*;q=0.1"})
    for name, value in (headers or {}).items():
        request.add_unredirected_header(name, value)
    if sys.platform == "darwin":
        # Reading macOS proxy preferences after Gunicorn forks can abort the worker.
        opener = build_opener(ProxyHandler(getproxies_environment()))
        return opener.open(request, timeout=timeout)
    return urlopen(request, timeout=timeout)


def read_manifest(url: str, timeout: float = 10, opener=open_firmware_url) -> dict:
    with opener(url, timeout) as response:
        data = json.load(response)
    if not isinstance(data, dict) or not isinstance(data.get("versions"), list):
        raise ValueError("Invalid firmware manifest")

    versions = []
    for entry in data["versions"]:
        if not is_s3_package(entry):
            continue
        filename = entry.get("download_url") or entry.get("filename")
        if not isinstance(filename, str) or not filename:
            continue
        download_url = urljoin(url, filename)
        if urlsplit(download_url).scheme not in ("http", "https"):
            continue
        package = {key: value for key, value in entry.items() if key not in {"target", "target_label"}}
        versions.append({**package, "download_url": download_url})
    return {"latest": catalog_latest(data.get("latest"), versions), "versions": versions}


def published_manifest() -> dict:
    with open_firmware_url(GITHUB_RELEASES_URL, timeout=10) as response:
        releases = json.load(response)
    if not isinstance(releases, list):
        raise ValueError("Invalid GitHub releases response")
    for release in sorted(releases, key=lambda release: bool(release.get("prerelease"))):
        if release.get("draft"):
            continue
        for asset in release.get("assets", []):
            if asset.get("name") == "versions.json" and asset.get("browser_download_url"):
                return read_manifest(asset["browser_download_url"], opener=open_firmware_url)
    return {"latest": None, "versions": []}
