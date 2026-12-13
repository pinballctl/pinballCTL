# Single-board controller

Pinball CTL One is a proposed controller for a homebrew playfield. Revision C is an unbuilt design study. The released firmware cannot drive this board. For hardware that works with current releases, see [Hardware Compatibility](../developer-guide/hardware-compatibility.md).

## Coil voltage

The design groups 16 coil outputs into four banks of four. Each bank has its own positive supply feed and all banks share a ground. The aim is to let one machine use 12 V coils in some banks and 24 V coils in others. All coils in a bank must suit the same supply.

The external feed determines the voltage. A single onboard selector would force all banks to use the same voltage. Selecting a switch for each bank would require measured peak current, inrush and DC switching requirements. Those measurements are still outstanding.

## Replaceable bank fuses

Revision C adds four MINI blade fuse holders so a bank fuse can be replaced without soldering. F1 through F4 each precede one group of four outputs. The bank lights are downstream, so a dark light could mean either an open fuse or a missing supply.

No fuse rating has been approved. Selection depends on measured pulse loads, simultaneous activations, inrush, supply fault current and the limits of the wiring and PCB. Keep protection at the supply end of the incoming cables. A bank fuse may leave a stuck coil drawing normal current, so independent shutdown remains necessary.

## Indicators

| Marking | Intended meaning |
| --- | --- |
| PWR on each bank | Voltage is present on the bank. |
| 24V on each bank | An approximate high-voltage indication. A dark LED cannot confirm 12 V or prove power is off. |
| ARM and INHIBIT | The shared hardware enable and disable signals. Neither confirms current through a coil. |
| L1–L16 | Proposed red indicators for individual coil locks. These require new firmware. |

The proposed firmware would show a steady light for an identified lock and flash the affected channel for a latched fault when the source is known. A global inhibit alone cannot identify a faulty channel. Routine cooldown and a disabled configuration remain distinct from faults. See [Coil Safety](../technical-notes/esp32-s3-firmware.md#coil-safety) for current firmware behaviour.

## Logic tests and measurement limits

A standalone ESP32-S3 test sketch compiled and passed simulated checks for 64 matrix positions, eight direct inputs and 16 indicator outputs. It holds the coil enable request low. The test assumes disconnected bank feeds, empty fuse holders and no coils. KiCad found no layout violations or unconnected pads with the bundled footprints. Physical behaviour remains unverified.

The ESP can report software state. Measuring voltage, current, temperature or fuse continuity requires additional sensing hardware. The proposed expansion header leaves room for future sensors. The dashboard is unchanged.

## Validation still needed

Local layout checks covered trace spacing, connectivity, indicator pin assignments and drill alignment. They establish no safe operating current at either voltage. Before fabrication, the design needs independent schematic, footprint and layout review. Bench work must verify protection, thermal limits, voltage transients and shutdown with instrumented dummy loads. Firmware testing must also cover stale indicators, loss of communication and a stalled indicator bus without delaying shutdown.
