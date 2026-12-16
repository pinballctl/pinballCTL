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

<span id="supported-esp32-controllers"></span>

## Control hardware

| Component | Status | Notes |
| --- | --- | --- |
| ESP32-S3 development board | ✅ Supported | The sole firmware target. The [Test Bench pin map](../developer-notes/test-bench/wiring.md#esp32-s3-gpio-assignments) uses the Freenove ESP32-S3-WROOM Lite. |
| USB serial bridge (Pi ↔ ESP32-S3) | ✅ Supported | Required for normal operation |

Use the ESP32-S3 for controller PCB designs so pin assignments and peripheral assumptions stay consistent. Confirm the pinout of the exact S3 development board before wiring. See [Firmware](../user-guide/firmware.md) for the available packages.

## I/O and peripherals

| Component | Status | Notes |
| --- | --- | --- |
| MCP23017 I2C expander | Button inputs | One 3.3 V expander at 0x20 on GPIO12/13, with fourteen input channels. See the [test-bench expander wiring](../developer-notes/test-bench/wiring.md#i2c-button-expander). |
| Basic switches/buttons | ✅ Supported | Via mapped input flow |
| Solenoids/coils | ✅ Supported | Requires a suitable power driver. The ESP firmware enforces configured output limits. |
| RGB strips (configured in mapping) | ✅ Supported | Supported in current lighting flow |
| Other lighting drivers/chipsets | ⚠️ Limited | Depends on firmware support |

For detection and configuration, see [Hardware](../user-guide/hardware.md). For the parts in the bench design, see [Test Bench Components](../developer-notes/test-bench/shopping-list.md).
