"""Build and register pinballctl firmware packages for the configured ESP targets."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIRMWARE = ROOT / "src/firmware"
TARGETS = json.loads((ROOT / "src/pinballctl/config/firmware-targets.json").read_text())
DEFAULT_TARGET = "esp32s3"
VERSION = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")
APP_LIMIT = 0x180000
FLASH_LIMIT = 0x400000


def version_key(version):
    return tuple(map(int, VERSION.fullmatch(version).groups()))


def read_entries(directory):
    manifest = directory / "versions.json"
    if manifest.is_file():
        return json.loads(manifest.read_text()).get("versions", [])
    return []


def next_version(*directories):
    versions = [entry["version"] for directory in directories for entry in read_entries(directory)]
    major, minor, patch = max(map(version_key, versions), default=(0, 0, 0))
    return f"v{major}.{minor + 1}.0" if patch >= 20 else f"v{major}.{minor}.{patch + 1}"


def compile_target(work, target, version, notes):
    settings = TARGETS[target]
    build = work / target
    sketch = build / "src"
    shutil.copytree(FIRMWARE / "src", sketch)
    shutil.copyfile(FIRMWARE / "partitions.csv", sketch / "partitions.csv")
    (sketch / "version.h").write_text(f'#pragma once\n#define FW_VERSION "{version}"\n')
    output = build / "build"
    subprocess.run([
        "arduino-cli", "compile", "--fqbn", settings["fqbn"],
        "--build-path", str(output), str(sketch),
    ], check=True)
    app = output / "src.ino.bin"
    if app.stat().st_size > APP_LIMIT:
        raise ValueError(f"{target} app exceeds the {APP_LIMIT}-byte firmware partition")
    merged = (output / "src.ino.merged.bin").read_bytes()
    if len(merged) != FLASH_LIMIT:
        raise ValueError(f"{target} build did not produce a 4 MiB flash image")
    ota_data = output / "boot_app0.bin"
    ota_data.write_bytes(merged[0xE000:0x10000])
    suffix = version if target == DEFAULT_TARGET else f"{version}-{target}"
    entry = {
        "version": version,
        "target": target,
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "notes": notes,
        "size": app.stat().st_size,
    }
    files = {
        "filename": (app, f"firmware-{suffix}.bin", "sha256"),
        "partitions": (output / "src.ino.partitions.bin", f"partitions-{suffix}.bin", "partitions_sha256"),
        "bootloader": (output / "src.ino.bootloader.bin", f"bootloader-{suffix}.bin", "bootloader_sha256"),
        "boot_app0": (ota_data, f"boot-app0-{suffix}.bin", "boot_app0_sha256"),
    }
    for key, (path, name, checksum) in files.items():
        entry[key] = name
        entry[checksum] = hashlib.sha256(path.read_bytes()).hexdigest()
    return entry, [(path, name) for path, name, _ in files.values()]


def install(directory, packages):
    entries = {
        (entry["version"], entry.get("target", DEFAULT_TARGET)): entry
        for entry in read_entries(directory)
    }
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".firmware-", dir=directory) as temporary:
        work = Path(temporary)
        for entry, files in packages:
            entries[entry["version"], entry["target"]] = entry
            for source, name in files:
                shutil.copyfile(source, work / name)
                (work / name).replace(directory / name)
        ordered = sorted(entries.values(), key=lambda item: version_key(item["version"]), reverse=True)
        manifest = work / "versions.json"
        manifest.write_text(json.dumps({"latest": ordered[0]["version"], "versions": ordered}, indent=2) + "\n")
        manifest.replace(directory / manifest.name)
    print(f"Registered firmware in {directory}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["all", *TARGETS], default="all",
                        help="chip to build (default: all supported chips)")
    parser.add_argument("--version", help="release version (default: next patch)")
    parser.add_argument("--notes", default="", help="release notes for the new packages")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist/firmware",
                        help="package output directory (default: dist/firmware)")
    parser.add_argument("--no-register", action="store_true", help="skip installation into src/instance/firmware")
    args = parser.parse_args()
    if args.version and not VERSION.fullmatch(args.version):
        parser.error("--version must use X.Y.Z")
    instance = ROOT / "src/instance/firmware"
    directories = [args.output_dir] if args.no_register else [args.output_dir, instance]
    version = f"v{args.version.lstrip('v')}" if args.version else next_version(*directories)
    targets = TARGETS if args.target == "all" else [args.target]
    try:
        with tempfile.TemporaryDirectory(prefix="pinballctl-firmware-") as temporary:
            packages = [compile_target(Path(temporary), target, version, args.notes) for target in targets]
            for directory in dict.fromkeys(directories):
                install(directory, packages)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
