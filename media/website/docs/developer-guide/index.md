# Technical Guide

<span id="developer-guide"></span>

Pinball CTL runs the admin webapp, gameplay logic and presentation on a Raspberry Pi. An ESP32-S3 reads the playfield and drives hardware outputs. This guide explains the boundaries between those processes and how to develop and verify changes.

<span id="working-on-the-project"></span>

## Runtimes

| Guide | What it covers |
| --- | --- |
| [System Overview](../technical-notes/index.md) | Process boundaries, event flow and how configuration is deployed |
| [Pi Runtime](../technical-notes/app-layout.md) | Services, host event dispatch, game-state ownership and persistence |
| [USB Bridge](../technical-notes/bridge-protocol.md) | Framing, confirmations, configuration transfers and overload recovery |
| [ESP32-S3 Firmware](../technical-notes/coil-safety.md) | Driver execution, coil limits, arming and regression checks |
| [Godot Runtime](godot-runtime.md) | Display supervision, player commands and scene callbacks |
| [Web API](../technical-notes/modules-api-surface.md) | HTTP interfaces and long-running operations |
| [Gameplay Modes](../developer-notes/gameplay-modes.md) | Mode definitions and progress ownership |

## Development

- [Development and Testing](development.md) covers checkout setup, local services, firmware builds and validation.
- [Releases](releases.md) covers package contents, versioning and release verification.
- [Website](../developer-notes/website-and-search.md) covers the documentation build and GitHub Pages publishing workflow.

The [Test Bench](../developer-notes/test-bench.md) documents the physical course, wiring and parts. See [Hardware Compatibility](hardware-compatibility.md) when choosing a host, controller or peripheral.
