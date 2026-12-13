# Development and testing

This guide assumes an installed development checkout. See [Getting Started](../user-guide/getting-started.md#detailed-setup) for installation. Run the commands below from the repository root.

## Source layout

| Path | Responsibility |
| --- | --- |
| `src/pinballctl/webapp/` | Flask application, feature modules, templates and browser assets |
| `src/pinballctl/runtime/bridge/` | USB serial, framed commands, state and reconnect handling |
| `src/pinballctl/runtime/events/` | Host event ingress, routing and audit logs |
| `src/pinballctl/runtime/game/`, `ball/`, `scoring/` | Game lifecycle, physical ball observations and scoring |
| `src/firmware/` | ESP32 input/output runtime and safety |
| `src/pinballctl/runtime/godot/` | Godot media host |
| `media/backglass/` | Separately editable sample Godot projects |
| `media/website/docs/` | User, technical, developer and build guides, plus topic-based Developer Notes |
| `media/website/utils/` | Website build, checks and screenshot utilities |
| `tests/`, `utils/` | Regression tests and project utilities |

See [App Layout](../technical-notes/app-layout.md) to trace requests and locate persisted state.
The normal editable-checkout instance is `src/instance/`; it contains machine data,
media and logs. Keep those files and `.local/` backups out of source commits.

## Development targets

Use an editable checkout for the webapp, runtime and configuration flow. Use a Pi and a USB-connected [ESP32 controller](hardware-compatibility.md#supported-esp32-controllers) to verify deployment and reconnects. Use the ESP32-S3 for the full reference bench tests. The [Test Bench](../developer-notes/test-bench.md) supplies physical inputs and indicator loads. Check real switches, driver timing and shutdown under load on the target machine.

## Run the application

```sh
.venv/bin/pinballctl webapp start --host 127.0.0.1
.venv/bin/pinballctl status
.venv/bin/pinballctl webapp stop
```

The local webapp normally listens on port 8888. Use a separate instance for runtime testing. Use `all start` to run the webapp, bridge and media supervisor together. Disconnect output power before initial hardware tests.

Each component accepts `start`, `stop` and `restart`.

| Component command | Scope |
| --- | --- |
| `pinballctl all start` | Gunicorn, serial bridge and Godot supervisor |
| `pinballctl webapp restart` | Gunicorn |
| `pinballctl bridge start` | Serial bridge |
| `pinballctl godot restart` | Godot supervisor and display autoplay |

Use `pinballctl --help` for the command list and `pinballctl webapp start --help` for action options. In manual mode, pass any custom startup options again on restart, such as `pinballctl webapp restart --host 127.0.0.1` or `pinballctl bridge restart --port /dev/ttyACM0`. On a systemd installation, the component commands use the installed units and their configured settings.

`pinballctl webapp reload` reloads Gunicorn workers. The original `start`, `stop`, `reload`, `--web-only` options and `pinballctl service` commands remain available. Bare `pinballctl bridge` still runs the bridge in the foreground.

## Module interface layout

Use the shared module header for the page title and intro. Place page-wide
actions on the right and tabs directly below the header. Use the shared tab
and table styles in `core/static/css/interface.css` so spacing stays consistent
as actions wrap on smaller screens.

| Action | Appearance |
| --- | --- |
| Navigation, inspection and secondary actions | Neutral outline in the page header |
| Sync and device operations | Blue outline in the page header |
| Save and Add | Green outline in the page header |
| Destructive actions | Red outline in the page header and a filled danger button in confirmation dialogs |

Use Title Case for action labels and keep acronyms uppercase, as in
**Sync to ESP**, **Save Changes**, and **Add Row**. Pair action labels with their
leading Font Awesome icon. For icon-only controls, supply an accessible name
and a tooltip. Give JavaScript-rendered actions the same icon and label
markup through `pinballctlActions.setLabel`.

In a table section, put the title and actions in one centred
`table-section-header` row. The shared toolbar supplies the 12 px gap below
the entire row, keeping both sides aligned above the table. Put the primary
confirmation on the right in dialogs and drawers.

## Validation

Run the Python regression suite or the tests relevant to your change:

```sh
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m unittest discover -s tests -p 'test_bridge_connection.py'
```

Browser tests are the `tests/test_*_ui.cjs` scripts; run the affected script with
Node. Native firmware tests are in `tests/firmware/`. For example, the coil policy
core can be tested without connected hardware:

```sh
c++ -std=c++17 -Isrc/firmware/src tests/firmware/coil_safety_test.cpp -o /tmp/pinballctl-coil-safety-test
/tmp/pinballctl-coil-safety-test
```

The native policy test does not qualify physical switching timing, current or
thermal behaviour. Use [firmware regression checks](../technical-notes/esp32-s3-firmware.md#firmware-regression-checks) when
validating on hardware. Keep arming, watchdogs, timeouts and fault handling intact.
The [USB Bridge reference](../technical-notes/bridge-protocol.md) specifies serial framing, including typed JSON, binary blobs and compact events.

## Firmware and media builds

Run `bash utils/build-firmware.sh` to compile the shared firmware once per supported chip and package both builds under one version. Use `--target esp32` or `--target esp32s3` to build a single target. Packages go to `dist/firmware/` and are registered in `src/instance/firmware/` for ESPLink. For an isolated build, pass `--output-dir PATH --no-register`. The build stamps the version in a temporary sketch and uses the same partition table for compilation and packaging.

The manifest identifies a package by version and target. Each package contains the application, partition table, bootloader and OTA boot data with SHA-256 checksums. The target registry defines the Arduino board, ROM chip identity and bootloader address. The target-less legacy format identifies ESP32-S3 builds. For command-line flashing, select the target explicitly with `utils/upload-firmware.sh --target esp32`. The uploader defaults to `esp32s3` for existing workflows. When firmware has been built, the release script includes the manifest and binaries as GitHub release assets so the Firmware page can find them.

See [Godot Runtime](godot-runtime.md) for host commands and the [Godot Backglass tutorial](../user-guide/godot.md#run-and-export-the-vector-sample) for sample commands.

## Generated files and local work

- Website validation and local previews use temporary `build/website-*` workspaces that are removed afterwards. CI retains `build/site/` only until artifact upload, then removes it.
- `dist/firmware/` and release packages may be needed for device installation; do not clear all of `dist/` as a website cleanup.
- `build/`, Python bytecode and editor caches are generated output.
- `.local/` can contain recovery copies, reports and media backups. Review contents before deleting.
- `gunicorn.ctl` is a runtime socket; do not delete an active socket.
- Test-bench notes live in `media/website/docs/developer-notes/`; reviewed diagrams and illustrations live in `media/website/assets/docs/media/`. Preserve the current engineering sources in `media/website/design/test-bench/` separately from generated website output.

Update the affected website guides in the same change as application behaviour.
Use the [website build and checks](../developer-notes/website-and-search.md#build-output) before review.
