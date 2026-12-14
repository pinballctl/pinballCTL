# F3 power and protection review

**No release for power-up.** Supply fault current, wire sizes and lengths, full load inventory, coil curves, ratings and heat rise are unknown. The numbers here describe a calculation for engineering review. They are not fuse selections or operating limits. The assembly review leaves all blade fuses out, disables the logic feeds and omits the output permission links.

## Aggregate supply assumptions

Each total includes the entire rail across all four outlets, local loads and downstream through connections. Check all three rails at their simultaneous peaks. Keep separate voltages on separate branches and never parallel the supplies. Each positive feed needs its own appropriate return.

| Rail | Assumed regulated source | Illustrative aggregate load case | Bank holder |
| --- | ---: | --- | --- |
| 5 V | 7.5 A | 5.75 A before adapter overhead, further 5 V loads, losses and inrush | Core F3 |
| 12 V | 5 A | One 3 A pulse and 0.50 A total resistive load on Core and Output +8 | Core F2 |
| 24 V | 3 A | A 1.50 A pulsed dummy load only | Core F1 |

The 12 V and 24 V cases have **zero allowance for sustained hold or simultaneous pull-ins**. They do not qualify flippers. The 5 V calculation reserves 2.40 A for four strips of ten pixels at 60 mA each and 0.10 A for display and buffers. No 5 V lamps are included. The [bench example](../website/docs/developer-notes/test-bench/interface-board.md) with 102 pixels alone draws an estimated 6.12 A at full white. The DevKit is USB powered and its 5 V socket contact is disconnected.

## One data bus and four logic feeds

The [overview](Overview.svg) places Core at one end. CAN A and CAN B share a single transceiver, termination link and logic eFuse. A central Core would split the same group 1 allowance across both directions. Keep the network linear with one 120 Ω termination at each physical end. The [Section 5 adapter](section/Connections.csv) adds no termination, transceiver or node address.

| Group | Core source | Local protection | Estimated logic load |
| --- | --- | --- | ---: |
| 1 | CAN A J19 and CAN B J20 together | Core U1 | 0.85 A |
| 2 | J13 after F6 | Section 5 U1 | 0.80 A |
| 3 | J14 after F7 | Section 5 U1 | 0.80 A |
| 4 | J15 after F8 | Section 5 U1 | 0.80 A |

The three section feeds and general J12 outlet share the upstream F3 bank fuse with the strip feeds and Core logic feed. The 24 V and 12 V banks each retain four outlet pairs. F4 and F5 protect the two Core strip branches. Each later group needs a separate two-conductor cable from Core. A Section 5 adapter passes reference ground, CAN low and CAN high between J2 and J3. **J2 pin 4 has no connection.** J1 accepts 5 V and ground only. U1 feeds J3 pin 4 when enabled. Never bypass the break, backfeed a group or use the CAN reference as a substitute for a broken load return.

On [Input +8](switches/Connections.csv), J4 and J5 pass LOAD and RETURN independently of CAN power and ground. A supply on these blocks cannot power the node. All active nodes take logic power from pin 4, including the gate drivers on Coil +2 and Output +8. The load blocks on the other modules share ground with logic and pass the incoming load voltage unchanged. The Coil +2 pair fuse covers local windings only. The through connection remains upstream of it.

### Budget and cable loss

At an assumed 100 mA per node plus 50 mA for Core’s logic branch, the 32 modules would require 3.25 A from a single feed. Feeding just the eight Input +8 boards separately in the example mix would still leave 2.45 A. Four sections keep the estimated demand on each eFuse below 0.90 A. The total is still 3.25 A plus 2.50 A for lighting, buffers and display. The resulting 5.75 A exceeds a 5 A source. The 7.5 A review assumption leaves 1.75 A before additional loads, adapter overhead and derating.

The 100 mA allowance is unmeasured. The [TCAN3413](https://www.ti.com/lit/ds/symlink/tcan3413.pdf#page=5) specifies up to 60 mA in a dominant condition into 50 Ω. The [STM32G0B1](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) adds processor, peripheral and I/O demand. Measure each node type under maximum traffic, actuator switching, indicator load and startup. Addresses, arbitration delay, bus length, stubs, timing, capacitance and a disconnected section all require validation before approving a node count.

- With 20 mΩ of round-trip resistance per cable link and eight equally spaced 100 mA loads, the last module loses 0.1 × 0.02 × (8 + 7 + … + 1) = 0.072 V. The corresponding 32-node figure is 1.056 V.
- A 150 mΩ section eFuse at 0.80 A would lose around 0.12 V. A 4.75 V source would then leave approximately 4.56 V at the last board before branch wire, fuse holders, copper and ripple. The [UCC27524A](https://www.ti.com/lit/ds/symlink/ucc27524a.pdf) needs at least 4.5 V. This is very little margin. Measure the worst socket and gate drive under load. Shorten the group or revise protection and cabling if the margin fails.

### Feed protection and start-up

- Core uses a [TPS25940L](https://www.ti.com/lit/ds/symlink/tps25940.pdf#page=19). R3 at 82 kΩ gives a nominal overload threshold of 89 / 82 ≈ 1.09 A. R1 is omitted and R2 pulls the enable low. C1 at 22 nF gives about 9.13 ms nominal ramp at 5 V.
- Each adapter uses a [TPS26601](https://www.ti.com/lit/ds/symlink/tps2660.pdf#page=21). R1 is an omitted series link. R6 at 12 kΩ sets approximately 1 A. R8 at 402 kΩ between MODE and RTN selects active limiting with latch-off. C2 at 220 nF gives about 8.8 ms by equation 2. The 28.7 kΩ / 10 kΩ and 34.4 kΩ / 10 kΩ dividers target 4.61 V rising undervoltage and 5.28 V rising overvoltage. Include tolerance, hysteresis, D1 leakage, transients and input sag. Confirm reliable startup at the lowest available feed voltage. The thermal pad and pin 8 connect to RTN. Pin 9 is system ground. Keep these nets separate.
- Direct capacitance on the logic rail is nominally 2.1 µF on Core, 10 µF on Section 5, 10 µF on Input +8 or Light +2, 12.2 µF on Coil +2 and 14.4 µF on Output +8. A group with two inputs, two outputs, three coils and one light module adds 95.4 µF. Charging the first group’s 97.5 µF at 5 V over 9.13 ms averages 53 mA. Each later group’s 105.4 µF over 8.8 ms averages 60 mA. A 10 nF ramp part on Section 5 would predict about 1.32 A of ideal charging current. Check the assembled capacitor at bias, regulator startup, load steps, current limiting, thermal shutdown and fault recovery.

## Release gates

1. Select source protection, per-wire protection and [mini blade fuses](https://www.keyelco.com/product.cfm/product_id/306) from measured fault currents, time-current curves, voltage, breaking capacity, ambient derating, cable and connector limits and clearing energy. A limited source may fail to clear a fuse. Check upstream and downstream coordination. A bank fuse cannot automatically protect thinner branch wiring. Output +8 has no onboard branch fuse or inductive suppression.
2. Independently review connector polarity, reverse input and transient protection, open returns, backfeed, copper necks and via temperature. Loss of any logic supply must drop every load, including when gate-driver power remains. Core R34, Output +8 R11 and Coil +2 R11 stay omitted. Check independent power removal, the [watchdog](https://www.ti.com/lit/ds/symlink/tps3431.pdf), fault latching and safe starts on isolated logic fixtures.
3. Prove local and ESP safety enforcement before testing a powered stage. Validate voltage drop, current, heat and faults with protected dummy loads. See [Coil +2 control](coils/Control.md) for mechanism-specific tests. No real coil or hold operation has been approved.
