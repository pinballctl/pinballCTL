# Technical Guide

<span id="developer-guide"></span>
<span id="technical-notes"></span>
<span id="system-overview"></span>

Pinball CTL separates playfield control from game logic. The ESP32 controller reads switches and drives outputs. The Raspberry Pi runs gameplay, scoring, sound and displays. The browser connects to the Pi's admin webapp to configure the machine and inspect its state.

## Services and connections

![The admin webapp, bridge, game runtime and backglass run on the Pi. The USB bridge sends configuration, commands and heartbeats to the ESP and receives events and status. The ESP reads switches and drives playfield outputs.](/media/pinballctl-architecture.svg)

<span id="runtime-reference"></span>

### Runtimes

| Component | Responsibility |
| --- | --- |
| [Pi Runtime](../technical-notes/app-layout.md) | Owns game and ball state, scoring, host rule evaluation and audio. Persists game state and publishes committed events. |
| [USB Bridge](../technical-notes/bridge-protocol.md) | Owns the serial connection. Sends commands and heartbeats, correlates replies, and queues playfield events for the Pi runtime. |
| [ESP32 Firmware](../technical-notes/esp32-s3-firmware.md) | Debounces inputs, runs supported local rule actions, drives outputs and enforces coil safety. |
| [Godot Runtime](godot-runtime.md) | Runs the display player. The media supervisor manages display processes and provides scene events and leaderboard access over a private loopback interface. |

The Flask admin webapp handles configuration and diagnostics through the [Web API](../technical-notes/modules-api-surface.md). On a systemd installation, the bridge, game runtime and display playback can continue while the admin web service is stopped.

## One event pipeline

![The Pi and ESP publish and receive events through the bridge. Each evaluates its own rule actions. The Pi handles game state and presentation, while the ESP handles lighting playback and hardware outputs.](/media/pinballctl-event-pipeline.svg)

With rules runtime version 3 deployed through Rules Sync, one rule can run actions on both sides of the USB link. For example, a flipper switch can trigger a local output on the ESP while the same switch edge reaches the Pi and triggers an audio cue.

The Pi evaluates rules that depend on host state or trigger history. If a host rule requests an output, the ESP checks freshness and applies its output limits before acting. The Pi also processes gameplay state, including [Gameplay Modes](../developer-notes/gameplay-modes.md). [Trace a switch event](../technical-notes/bridge-protocol.md#physical-and-live-view-inputs)

## Save, sync and verify

1. Save a hardware mapping or ruleset in the web interface. The Pi stores the editable source in its instance directory.
2. Run the relevant Sync action. The Pi compiles the deployment files and sends them through the bridge. Sync status reports whether the ESP applied them.
3. With coil power disconnected, test one mapped input. Compare Logs, Playfield Live View and Coil Safety status with the observed response.

<span id="working-on-the-project"></span>

## Development

- [Development and Testing](development.md) covers the source layout, local services, firmware builds and tests.
- [Create Releases](releases.md) covers package contents, versioning and release verification.
- [Website](../developer-notes/website-and-search.md) covers the documentation build and publishing workflow.

See [Hardware Compatibility](hardware-compatibility.md) when choosing a host, controller or peripheral. The [Test Bench](../developer-notes/test-bench.md) documents the physical course, wiring and parts.
