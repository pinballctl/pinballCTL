# F2 prototype load assumptions

**Unverified design inputs only.** No supply fault-current data, wiring schedule or complete load inventory is available. The values below define calculations for review. They do not establish safe operating limits. No live load or fault tests have been performed.

## Shared budget

The budget applies to each complete rail, including local loads, all four outlets and everything downstream. The assumed peak may occur on all three rails at once. Feed voltage does not change at a through connector. A downstream voltage change requires a fresh branch. Never parallel supply outputs.

| Rail | Assumed regulated source | Initial aggregate load case | Candidate bank fuse, for analysis only |
| --- | ---: | --- | --- |
| 5 V | 5 A | 4 strips × 10 pixels × 60 mA + 0.40 A CAN logic + 0.10 A display and buffer allowance = 2.90 A | Core F3, 5 A |
| 12 V | 5 A | One 3 A pulse plus 0.50 A of resistive loads = 3.50 A peak | Core F2, 5 A |
| 24 V | 3 A | 1.50 A pulsed dummy load only. No approved 24 V coil | Core F1, 3 A |

These are deliberately small prototype cases. Each strip has a 0.60 A allowance. The [bench lighting calculation](../website/docs/developer-notes/test-bench/interface-board.md) for 102 pixels gives 6.12 A at full white, which exceeds this entire 5 V budget. The USB-powered DevKit is accounted for separately. Four 0.60 A strips use all of the lighting allocation. Any 5 V lamps must come out of that same budget. The 0.50 A resistive load case covers both Core and Output +8 together on 12 V. It is not a per-channel allowance.

## Protection assessment

- The [Keystone 3568](https://www.keyelco.com/product.cfm/product_id/306) PCB holders accept mini blade fuses. Initial comparison values for the [Littelfuse 297 series](https://www.littelfuse.com/assetdocs/littelfuse_datasheet_297_mini32v.pdf?assetguid=42c9dd21-a88e-4328-8e67-2f832444faf1) are 2 A per strip holder, 4 A for a 12 V Coil +2 pair or 2 A for a 24 V dummy-load pair. These are study values only. The fuse holders in the review assemblies are empty. Check the actual fuse voltage, interrupt rating, ambient derating, fault current and clearing energy against every wire and trace. A current-limited source may never clear a same-current fuse. The local and upstream values do not prove selective clearing.
- Core has one fuse per bank, not per outlet. A shared bank fuse does not protect every smaller downstream cable. Output +8 has no onboard branch fuse or inductive suppression. Require appropriately protected incoming and outgoing wiring, source-side fault interruption, reverse-polarity and transient protection. A through connector carries all downstream current. Prove the behaviour of an open ground, loss of USB, a missing rail, reversed input and a shorted output in an engineering review before power-up.
- The [TPS25940L](https://www.ti.com/lit/ds/symlink/tps25940.pdf) only covers the CAN logic branch. The 82 kΩ programming resistor, 4.7 nF ramp capacitor and 10 kΩ monitor burden are preliminary. Core R1 is omitted. Check inrush, foldback, start behaviour and the far-end voltage under combined logic load. The CAN ground is a signal reference and must not become a high-current substitute return.
- Core R34, Output +8 R11 and Coil +2 R11 are omitted output-permission links. Verify default-off behaviour across power sequences, including loss of 3.3 V while the 5 V gate drivers remain live. The [TPS3431](https://www.ti.com/lit/ds/symlink/tps3431.pdf) detects missed watchdog edges. Its output is not a latched disconnect. The [UCC27524A](https://www.ti.com/lit/ds/symlink/ucc27524a.pdf) and [MOSFETs](https://www.ti.com/product/CSD18540Q5B) require adequate local supply and gate voltage even at the end of a chain. Red LEDs show commands only.
- The [12 V HS-1564B bench case](../website/docs/developer-notes/test-bench/interface-board.md#launcher-pulse-protection) assumes one channel at a time, a 10 ms command, a 20 ms firmware maximum, a 30 ms absolute cutoff target and at least 1 s off. The 330 kΩ and 100 nF timing pairs are omitted. The [CD74HC221](https://www.ti.com/product/CD74HC221) nominal factor at 4.5 V would give 23.1 ms. F2 uses 3.3 V, so that estimate cannot prove its timing. Require tolerance, temperature and repeat-trigger testing. The circuit cannot enforce the complete off interval or interrupt a shorted MOSFET on its own.
- The [STPS5L60S](https://www.st.com/resource/en/datasheet/stps5l60.pdf) is an SMC flyback candidate. Coil inductance and repetition are unknown. Check stored energy, current decay, release delay, cable transients and switch voltage on both supply options. Require an independent power disconnect, fault sensing and latched fault handling before a coil can be connected. The fault LED is a logic signal. A continuously energised coil can overheat below a fuse’s clearing current.

## Evidence required for release

1. Independently review all electrical pinouts, land patterns, thermal vias, connector polarity, service access, copper thickness, trace necks, ground paths, decoupling loops and fuse placement. Confirm ground continuity under the signal routes and check CAN pair geometry and the antenna region.
2. Resolve protection and inhibit circuitry in CAD. Obtain manufacturer review of stack-up, drilling, mask, board edges and assembly data. Validate logic first on isolated fixtures with all load power absent.
3. Confirm current consumption, oscillator startup, bus termination, addressing, safe defaults, error handling and voltage drop at every node. Exercise power interruption and restart with no automatic actuation.
4. Use protected dummy loads before considering real devices. Record peak and continuous current, connector and semiconductor temperatures, transient voltages and loss of supply. Measure cutoff with a stuck command and a stopped CPU. Reject unintended activation and verify independent interruption. Repeat at tolerance limits and maximum simultaneous load.
