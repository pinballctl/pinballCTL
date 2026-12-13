#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LIBS_REQUIRED=(
  "ArduinoJson"
  "ArduinoOTA"
  "MPU6050"
  "https://github.com/johnrickman/LiquidCrystal_I2C"
  "FastLED"
  "Adafruit NeoPixel"
)

log() { echo "$*" >&2; }
fail() { log "$*"; exit 1; }
need_cmd() { command -v "$1" >/dev/null 2>&1 || fail "Missing required command: $1"; }

check_deps() {
  log "Checking required commands..."
  need_cmd arduino-cli
  need_cmd python3

  log "Ensuring core and libs..."
  if ! arduino-cli core list | grep -q '^esp32:esp32'; then
    log "Installing ESP32 core..."
    local esp32_index=https://espressif.github.io/arduino-esp32/package_esp32_index.json
    arduino-cli core update-index --additional-urls "$esp32_index"
    arduino-cli core install esp32:esp32 --additional-urls "$esp32_index"
  fi

  for lib in "${LIBS_REQUIRED[@]}"; do
    ensure_lib "$lib"
  done
}

lib_present_regex() {
  local pattern="$1"
  arduino-cli lib list --format json | python3 -c '
import json, re, sys
installed = json.load(sys.stdin)["installed_libraries"]
sys.exit(not any(re.search(sys.argv[1], item["library"]["name"], re.I) for item in installed))
' "$pattern"
}

ensure_lib() {
  local spec="$1"
  if [[ "$spec" == http* ]]; then
    local pattern='^LiquidCrystal[ _]?I2C$'
    if lib_present_regex "$pattern"; then
      log "Library already present: LiquidCrystal I2C"
      return 0
    fi
    log "Installing (git) LiquidCrystal I2C"
    ARDUINO_LIBRARY_ENABLE_UNSAFE_INSTALL=true arduino-cli lib install --git-url "$spec"
  else
    local name_regex="^${spec//+/\\+}$"
    if lib_present_regex "$name_regex"; then
      log "Library already present: $spec"
    else
      log "Installing $spec"
      arduino-cli lib install "$spec"
    fi
  fi
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  exec python3 "$SCRIPT_DIR/build-firmware.py" "$@"
fi
check_deps
exec python3 "$SCRIPT_DIR/build-firmware.py" "$@"
