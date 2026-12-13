"""Supported firmware targets and manifest compatibility defaults."""

import json
from pathlib import Path

DEFAULT_TARGET = "esp32s3"
TARGETS = json.loads((Path(__file__).resolve().parents[2] / "config/firmware-targets.json").read_text())

PARTITIONS_ADDRESS = "0x8000"
BOOT_APP0_ADDRESS = "0xe000"
APP_ADDRESS = "0x10000"


def firmware_target(entry: dict) -> str:
    return entry.get("target") or DEFAULT_TARGET
