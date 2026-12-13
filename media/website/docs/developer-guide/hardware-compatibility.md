# Hardware Compatibility

This reference lists the hosts, controller boards and peripherals used or evaluated with Pinball CTL. Match the exact board, driver and supply to the hardware mapping before wiring. A discovered device confirms communication. Check the manufacturer's electrical limits and pin assignments separately.

## Support levels

| Status | Meaning |
| --- | --- |
| ✅ Supported | Used and verified in this project |
| ⚠️ Limited | Partially tested or expected to work, but not fully validated |
| ❓ Unknown | Not tested yet |

## Core platform

| Component | Status | Notes |
| --- | --- | --- |
| Raspberry Pi 5 | ✅ Supported | Main runtime platform |
| Raspberry Pi OS (64-bit) | ✅ Supported | Recommended for Pi 5 |
| macOS (development host) | ✅ Supported | Used for development workflow |
| Other Linux distributions | ⚠️ Limited | Likely workable but not formally tested |
| Windows development host | ❓ Unknown | Not validated yet |

## Supported ESP32 controllers

Use the **ESP32-S3** for a new cabinet or for following the Test Bench wiring. The **ESP32-WROOM-32** is a secondary target for USB bring-up and direct-GPIO bench development.

| Controller | Firmware target | Support and validation |
| --- | --- | --- |
| **ESP32-S3** | `esp32s3` | Reference controller for switches, outputs, lighting and the MCP23017 button expander. The [Test Bench pin map](../developer-notes/test-bench/wiring.md#esp32-s3-gpio-assignments) is for the Freenove ESP32-S3-WROOM Lite. |
| **ESP32-WROOM-32** (classic ESP32) | `esp32` | Bench support. Verified flashing, USB-to-UART communication, live heartbeats and LittleFS. The pin profile exposes a conservative set of direct GPIOs. Switches, outputs, rules and lighting still need full hardware validation. The MCP23017 expander is unavailable on this target. |
| Other ESP32 families | — | No firmware packages or pin profiles are provided. |

The two targets use the same USB bridge protocol and separate firmware images. Match the chip target in [Firmware](../user-guide/firmware.md) and verify the reported profile in [ESPLink](../user-guide/esplink.md). Use a USB data cable for the first connection and check your exact development board's pinout before wiring. The S3 bench wiring is specific to its board and GPIO assignments. If the firmware catalogue has no package for your target, see [firmware builds](development.md#firmware-and-media-builds).

## I/O and peripherals

| Component | Status | Notes |
| --- | --- | --- |
| MCP23017 I2C expander | ESP32-S3 button inputs | One 3.3 V expander at 0x20 on GPIO12/13, with fourteen input channels. See the [test-bench expander wiring](../developer-notes/test-bench/wiring.md#i2c-button-expander). |
| Basic switches/buttons | ✅ Supported on the ESP32-S3 reference setup | Via mapped input flow |
| Solenoids/coils | ✅ Supported on the ESP32-S3 reference setup | Requires a suitable power driver. The ESP firmware enforces configured output limits. |
| RGB strips (configured in mapping) | ✅ Supported on the ESP32-S3 reference setup | Supported in current lighting flow |
| Other lighting drivers/chipsets | ⚠️ Limited | Depends on firmware support |

For detection and configuration, see [Hardware](../user-guide/hardware.md). For the parts in the bench design, see [Test Bench Components](../developer-notes/test-bench/shopping-list.md).
