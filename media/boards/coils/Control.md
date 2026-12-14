# Coil +2 control review

**F3 is disabled and unqualified.** This is a description of the candidate circuit and the firmware it would require. No firmware in this project runs the node. There is no approved pulse, hold or thermal envelope. Leave the fuse, hold shunts, R11, timing parts, threshold settings and external-enable links out.

## Two actuators, four winding drivers

J4 and J5 pass a single load rail from left to right. Select one compatible supply for the whole board, 12 V or 24 V. There is no voltage conversion. A mixed-rail winding arrangement needs a different interface. F1 feeds both local positive disconnects. Each actuator has a three-position output block with a switched positive, a P return and an H return. The two low-side switches are part of one logical actuator.

| Function | Assembly 1 | Assembly 2 |
| --- | --- | --- |
| Winding connector in left-to-right order | J6, CV1 / OUT1 / OUT2 | J8, CV2 / OUT3 / OUT4 |
| Hold routing | JP2 | JP3 |
| External active-low enable and reference | J7, R46 omitted | J9, R73 omitted |
| Disconnect, shunt, amplifier, comparators | Q1, R32, U14, U15 | Q6, R59, U17, U18 |
| Pulse and hold MOSFETs | Q3 and Q4 | Q8 and Q9 |
| Gate driver and flyback diodes | U16, D9 and D11 | U19, D14 and D16 |
| Current ADC, run, pulse request, PWM request | PA0, PA2, PA4, PA6 | PA1, PA3, PA5, PA7 |
| Ready feedback | PB11 | PB12 |

Pin 2 of each selector receives the gated hold request. The open selector leaves both routes pulled low. Pin 1 routes the request to the P driver for a single winding with approved reduced-current hold. Pin 3 routes it to H for a separate hold winding. The selector controls a logic signal. It never selects a supply. There is no automatic detection of selector position, coil type or polarity. A wrong shunt or wiring fault can put hold energy into the power winding. Confirm actual selector position against the node configuration before any release.

A device described as having built-in hold may contain a second winding, an end-of-stroke switch or a complete driver. A compatible external controller could use the optional 2N7002 open-drain output with a 220 Ω series resistor. This output follows the bounded RUN window when its link is present. It does not source power, encode a winding drive waveform or provide isolation. Establish the controller’s input current, pull-up, polarity, reference and required safety contacts. The external controller remains responsible for its own energy limits. J7 and J9 have no current feedback from a separately powered mechanism.

## Interlocks

- PB1 requests arm. PB2 services the [TPS3431](https://www.ti.com/lit/ds/symlink/tps3431.pdf). The 10 kΩ CWD pull-up with SET1 high targets a 200 ms watchdog interval. It cannot limit a power stroke by itself. The unpopulated R11 keeps ARM_LINK low. U5 combines arm, watchdog and link.
- A low output from either peak comparator clears its half of the U9 latch. U8 requires both READY signals and ENABLE. A trip disables both actuators. PB14 is a shared rearm clock. Firmware must require an intentional reset after a trip, clear every outstanding request and check both RUN inputs low before arming. The hardware cannot impose all of these software preconditions. PB10 drives the fault LED. The P and H LEDs indicate requests before final driver enable.
- U6 and U7 are [dual non-retriggerable timers](https://www.ti.com/lit/ds/symlink/cd74hc221.pdf). A rising RUN request starts a short pulse window and a separate maximum-on window. U10 requires RUN, the longer window and SAFE for ON. ON drives the high-side disconnect and both low-side driver enables. U11 limits CMD to the short window. Hold requires its complement, HREQ and a below-threshold comparator output. U12 gates hold and U13 combines the selected single-winding path with the initial pulse.
- A 20 mΩ shunt and gain-20 [INA240A1](https://www.ti.com/lit/ds/symlink/ina240.pdf) give a nominal 0.40 V/A. The [TLV3202](https://www.ti.com/lit/ds/symlink/tlv3202.pdf) pair provides a peak trip and a separate hold ceiling. The shunt measures combined winding current on that assembly. The flyback cathodes return to the disconnect side of the shunt so recirculation also crosses it. Check input transients, offset, routing error, common-mode behaviour, propagation delay, ripple and comparator chatter. The hold comparator bounds the requested waveform. Closed-loop regulation still needs measured current and node firmware.
- The [gate drivers](https://www.ti.com/lit/ds/symlink/ucc27524a.pdf), [power switches](https://www.ti.com/product/CSD18540Q5B), [high-side devices](https://www.infineon.com/part/IRFR9024N) and [flyback candidates](https://www.st.com/resource/en/datasheet/stps5l60.pdf) need loss, gate margin, release-time and energy checks. Verify the P-channel gate clamp and turn-off under load. A welded low-side switch can conduct until the positive disconnect opens. A fuse alone cannot detect all dangerous hold currents.

## Conditions for any future release

1. Establish a part-specific winding and supply manifest including resistance cold and hot, inductance, wiring, internal suppression, end-of-stroke behaviour, allowable pulse, current, hold duty, temperature and cooldown. The [12 V bench example](../../website/docs/developer-notes/test-bench/interface-board.md#launcher-pulse-protection) describes one launcher. Do not transfer its limits to a flipper.
2. R15, R16, C15 and C16 reserve the pulse timing. R17, R18, C18 and C19 reserve maximum-on timing. These values are placeholders. Validate actual timings at 3.3 V across tolerance, bias, age and temperature. R26, R28, R53 and R55 are unset. A missing timing network can behave unpredictably. Retain the independent arm lock and keep load power absent.
3. Require ESP arming, PIN Safe, heartbeat freshness, current limits and latched-fault handling in addition to local STM32 enforcement. The [ESP local modes](../../website/docs/technical-notes/esp32-s3-firmware.md#coil-operating-modes) do not implement module control. Enforce one pulse per valid actuation, finite hold, release, cooldown, maximum combined demand and a short communication timeout. Ignore duplicate, replayed and stale commands. No automatic hold or pulse after reconnect, brownout or reset.
4. Prove logic on an isolated fixture with no load supply. Simulate stuck RUN, stuck PWM, absent clocks, mismatched selectors, comparator faults, MCU reset, CAN loss and recovery. Check both outputs and disconnects on every fault. Validate the independent shutoff path with protected dummy loads before any real winding. Measure simultaneous pull-in and hold, shorted-switch behaviour, flyback, winding temperatures and trip response. No test here establishes single-fault safety.
