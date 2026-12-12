# Interface Boards

Prototype 4 uses small **2.54 mm stripboard** circuits you can build and test one at a time. Each drawing shows the connections on top and the copper strips underneath. A **black X** marks a hole where the copper must be cut.

For the meter checks, disconnect power, the ESP and the loads, then let any capacitors discharge. Touch the meter probes together first. A good wire or intact strip reads close to that value. **OL** means the meter sees an open circuit.

<span id="single-soldered-interface-board"></span>
<span id="board-layout-and-fitted-parts"></span>
<span id="input-connections"></span>
<span id="pull-up-pull-down"></span>
<span id="wiring-diagram-and-harness"></span>
<span id="copper-side-links"></span>
<span id="mounting"></span>

## Five-channel pull-up / pull-down board

Use **9 × 9 hole stripboard** with the copper running along the numbered rows. Each channel has one row. The IN wire goes to the controller and the OUT wire goes to the button or driver. Two copies cover all ten buttons. Use another copy for the two lamp triggers if you want them on their own board.

**Parts per board** · One 9 × 9 stripboard, one **¼ W resistor per channel** (five **4.7 kΩ** for a full button board, or two **10 kΩ** for the two lamp triggers) and **22 AWG** hookup wire. Solder the harness wires directly. The layout needs zero plug connectors and no separate jumper wires.

[![Five-channel stripboard with the controller wires labelled IN, device wires labelled OUT, and a flipped solder view with intact copper strips.](./media/test-bench-pull-board-5-channel.svg)](./media/test-bench-pull-board-5-channel.svg)

1. Connect ESP **3V3 IN to A1** and common **GND IN to A2**. Leave the copper strips intact.
2. For each channel, connect the controller to **column A** and the device to **column I**, in the same row. Connect each button’s **NO** contact or driver trigger to OUT. Connect button **COM** and driver control returns to common GND.
3. Fit one resistor per channel using the table. For a **button**, use **4.7 kΩ** and connect the rail end to **row 1**. For an **active-high lamp trigger**, use **10 kΩ** and connect the rail end to **row 2**. Keep the resistor leads above the unused holes. Leave unused channels open.

| Channel | Controller IN | Device OUT | Resistor to row 1 for pull-up | Resistor to row 2 for pull-down |
| --- | --- | --- | --- | --- |
| 1 | A5 | I5 | C1–C5 | C2–C5 |
| 2 | A6 | I6 | D1–D6 | D2–D6 |
| 3 | A7 | I7 | E1–E7 | E2–E7 |
| 4 | A8 | I8 | F1–F8 | F2–F8 |
| 5 | A9 | I9 | G1–G9 | G2–G9 |

**Power-off checks** · Before placing resistors, check **A1 to A2** and adjacent signal rows for **OL**. After soldering, each pair **A5–I5** through **A9–I9** should have continuity. Each populated row should measure about **4.7 kΩ** to **A1** for a button, or **10 kΩ** to **A2** for a lamp trigger. Check **A1 to A2** again for **OL**. With a button connected, check that its signal has continuity to GND only while the button is pressed.

Use the [bench GPIO plan](wiring.md#esp32-s3-gpio-assignments) to assign channels. **GPIO41 and GPIO42** read the black flipper buttons. **GPIO21 and GPIO47** command the yellow lamp drivers. Confirm that the drivers are active-high and stay off through startup and reset before applying lamp power.

## RGB strip interface

The ESP32-S3 sends **3.3 V data** from GPIO18, which a WS2812B strip powered at **5 V** may read unreliably. The board’s **74AHCT125** buffer accepts the 3.3 V signal and sends the same data to the first pixel at 5 V logic levels. The **330 Ω series resistor** helps damp ringing on the data line, and the **10 kΩ pull-down** holds the buffer input low while the ESP pin is undriven. The board also passes fused 5 V power and common ground from the bench supply to the strip. Its capacitors help steady that supply when the LEDs change brightness. [TI datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf) · [LED wiring guidance](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices)

Plug the bench harness into **IN** on the left and the LED strip into **OUT** on the right. Both carry **+5 V, DATA and GND**. All the circuit components fit on one stripboard. Mount the assembly near the first pixel.

[![RGB buffer with three-pin IN and OUT connectors for +5 V, GND and DATA.](./media/test-bench-rgb-strip-hookup.svg)](./media/test-bench-rgb-strip-hookup.svg)

| Connector pin | IN → stripboard | Stripboard → OUT |
| --- | --- | --- |
| **1 · Red +5 V** | Fused 5 V → **A13** | **K13** → strip +5 V |
| **2 · DATA** | ESP **GPIO18** → **A14** | **K14** → strip **DIN** |
| **3 · Black GND** | Supply negative and ESP GND → **A15** | **K15** → strip GND |

Use **Molex Mini-Fit Jr. three-way locking housings, 4.20 mm pitch**, with the crimp contacts below. The matched Mini-Fit Plus HCS system is rated up to **11 A per contact** with 18 AWG in this three-way wire-to-wire configuration. Use short pigtails and secure them to the board carrier. The rib marks pin 1. Fit the matching plug to the strip’s input lead and check the strip’s **+5 V, DIN and GND** markings before making the connections. Unplug with power off. [Molex current ratings and derating, section 4.3](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/457/45750/PS-45750-001-001.pdf#page=9)

| Qty for board and mating leads | Part |
| --- | --- |
| 1 | **11 × 16** stripboard, 2.54 mm pitch |
| 1 | **SN74AHCT125N** DIP-14 IC, with an optional DIP-14 socket |
| 1 each | **10 kΩ** and **330 Ω** through-hole resistors, **¼ W** |
| 1 | **100 nF / 25 V** ceramic capacitor, 2.54 mm lead pitch |
| 2 | **470 µF / 16 V** radial electrolytic capacitors, 5.08 mm lead spacing, body up to 10 mm across |
| 2 each | **39-01-4037** plug housings for board IN and the strip, and **39-01-4030** receptacle housings for board OUT and the supply harness |
| 6 each | **46012-1142** pin contacts and **45750-1112** socket contacts, tin-plated and matched to 18 AWG |
| 2 links and the power leads | **18 AWG (0.82 mm²)** stranded copper, red and black |
| 1 | **7.5 A / 32 V DC Littelfuse ATOF** blade fuse and holder on the 5 V LED feed |

Use **18 AWG** at the connector crimps and **22 AWG** for the small insulated jumpers. The board design allows **6.12 A at 5 V** for 102 pixels at 60 mA each. The specified fuse allows **7 A at 20 °C** and **6 A at 65 °C** in the manufacturer’s fixture. Measure the heaviest lighting pattern, check the fuse and holder temperature in the enclosure, and confirm the strip leads and their joints can carry the load. [ATOF fuse chart](https://www.littelfuse.com/assetdocs/littelfuse-datasheet-287-atof?assetguid=43dcdce8-8ca2-426f-8998-7e326f048d40#page=3)

[![RGB stripboard with two three-pin pigtails and all components and jumpers. The solder view shows eight cuts. A separate close-up shows the two 18 AWG reinforcement links.](./media/test-bench-rgb-strip-board.svg)](./media/test-bench-rgb-strip-board.svg)

1. Cut **11 × 16 holes** from 2.54 mm stripboard, with the copper running along the rows. Make eight track cuts at **E3–E9** and **E14**. The cut at E14 separates the IN and OUT data contacts. With power off, check that the left and right halves of each cut strip are separate.
2. Fit the **74AHCT125** in **D3–D9 and G3–G9**, notch toward row 2. Fit the other parts using the table below. Match the stripes on C2 and C3 to the negative holes on row 15.
3. Fit all insulated jumpers on top. The red **F1–E13** jumper takes +5 V to row 1. The black **G2–E15** jumper takes GND to row 2. **A4–B14** carries incoming data to the chip. **B5–B10** takes buffered data to the 330 Ω resistor, which connects straight to the right half of row 14.
4. On the solder side, fit the red **18 AWG** link across **A13, C13, E13, I13 and K13**, and the black **18 AWG** link across **A15, C15, E15, I15 and K15**. Solder at every listed pad. Solder each power pigtail directly to its link at the labelled end. If a lead is too thick for its hole, route it around the edge and solder it at the same pad. Anchor the pigtails to the carrier before plugging the connectors in.

| Part | Fit between |
| --- | --- |
| **R1** · 10 kΩ | **C4–C11** |
| **R2** · 330 Ω | **F10–H14** |
| **C1** · 100 nF / 25 V | **H1–H2**, 2.54 mm spacing |
| **C2** · 470 µF / 16 V | **C13 (+)** to **C15 (−)** |
| **C3** · 470 µF / 16 V | **I13 (+)** to **I15 (−)** |

Dry-fit C2 and C3. Fit R2 first, sleeve its lead at H14 and leave clearance for it under C3. Support C3 with an insulating spacer if needed. The chip uses one buffer channel. The spare channels are disabled and their outputs **6, 8 and 11** stay open.

| Top-side jumper | Hole pairs |
| --- | --- |
| **+5 V** | B1–B6, K1–K3, J3–J4, K4–K7, F1–E13 |
| **GND** | A2–A3, B2–B7, A7–A9, B9–B11, G2–E15, I2–I5, J5–J8 |
| **DATA** | A4–B14, B5–B10 |

**Power-off checks** · Check the eight cuts on the bare board first. Before fitting the chip, check for continuity from **A13 to A1, K13 and G3** and from **A15 to A2, K15 and D9**. Check **A14 to D4** for continuity, **A14 to A15** for about **10 kΩ**, and **F10 to K14** for about **330 Ω**. **A14 to K14** should read **OL**. Check **A13 to A15** for a short. The capacitors can make the meter beep briefly, so wait for the reading to settle. Check every crimp against its pad with the mating leads plugged in and their supply and strip disconnected.

**First power-on** · With the strip unplugged, verify +5 V from OUT pin 1 to pin 3 and check the polarity at the strip’s plug. Connect the strip with power off. Under the brightest intended pattern, aim for a drop of **0.25 V or less** from the converter to the first pixel and verify voltage at the far end of the strip. If the far end dims or runs below the strip’s specified range, use shorter power runs, lower the load or plan a separately fused feed from the same 5 V source.

## LCD interface

The LCD can connect straight to the ESP **if its I²C interface supports 3.3 V logic and SDA and SCL idle at 3.3 V**. Check both lines with the display powered and its signal wires disconnected from the ESP.

If the LCD pulls the lines up to **5 V**, use the bidirectional **P20 level-shifter module**. The module contains the transistors. Solder its two six-pin headers directly into the stripboard. The reference photo shows **LV1, LV2, LV, GND, LV3, LV4** in column **C** and the matching **HV1, HV2, HV, GND, HV3, HV4** in column **G**, both read from row 2 to row 7. Dry-fit the actual module before soldering. The drawing requires **2.54 mm** between pins and **10.16 mm** between the two header rows. [P20 reference photo](./media/test-bench-parts/p20.jpg) · [Freenove LCD1602 reference](https://docs.freenove.com/projects/fnk0020/en/latest/fnk0020/codes/processing-lang/I2C-LCD1602.html) · [Espressif GPIO voltage tolerance](https://docs.espressif.com/projects/esp-faq/en/latest/esp-faq-en-master.pdf#page=268)

**Parts per board** · One **9 × 7** stripboard, one **P20** module, two **1 × 6** pin headers (usually supplied with the module), one insulated red **22 AWG** jumper for H1–H4 and 22 AWG hookup wire. Solder the harness wires directly. There are zero separate plug connectors.

[![The P20 module soldered into the stripboard on two six-pin headers, with all IN wires on the left and LCD OUT wires on the right. A red component-side jumper joins H1 and H4. The mirrored solder view shows five black X cuts.](./media/test-bench-lcd-stripboard.svg)](./media/test-bench-lcd-stripboard.svg)

1. Cut the copper at **E2, E3, E4, E6 and E7**, marked with black Xs. With power disconnected, check that each cut separates the two halves of its row. Leave **row 5** intact for common GND.
2. Fit the module in **C2–C7 and G2–G7**, with **LV1 at C2** and **HV1 at G2**. Solder both headers from underneath.
3. Fit one **insulated red jumper from H1 to H4** on the component side. It carries 5 V from row 1 to the LCD side of row 4. Solder only the two ends, at H1 and H4. Connect the wires using the table. Leave channels 3 and 4 spare. The MCP23017 and PCA9685 stay on the ESP’s 3.3 V side.

| Wire | IN from ESP or supply | Level-shifter pins | OUT to LCD |
| --- | --- | --- | --- |
| **SDA** | **A2** from GPIO12 | LV1 at C2, HV1 at G2 | **I2** |
| **SCL** | **A3** from GPIO13 | LV2 at C3, HV2 at G3 | **I3** |
| ESP **3V3** | **A4** | LV at C4 | |
| Fused logic **5 V** | **A1** | HV at G4 via **H1–H4** jumper | **I4** to VCC |
| Common **GND** | **A5** | C5 and G5 | **I5** |

**Power-off checks** · Before fitting the P20, check for **OL** from **C to G** across each cut row. Check **A2–C2**, **G2–I2**, **A3–C3** and **G3–I3** for continuity. After fitting the jumper, check continuity from **A1 to H1, H4 and I4** and from **A5 to C5, G5 and I5**. Check **A1 to A4**, **A1 to A5** and **A4 to A5** for shorts. When first powering the P20, leave the ESP’s SDA and SCL wires disconnected until the LCD is idle and you have measured the correct voltage on both sides.

## Launcher coil driver and flyback protection

[![Proposed DC coil circuit with independent pulse cutoff between the ESP and MOSFET driver. The diode bridges the coil terminals, stripe toward fused DC positive. The coil’s other terminal connects to the driver’s switched output.](./media/test-bench-launcher-coil.svg)](./media/test-bench-launcher-coil.svg)

A DC solenoid produces a voltage spike when the driver switches it off. A **flyback diode** across the coil gives that current somewhere to go and protects the driver. If the chosen driver already provides a suitable clamp, check its instructions before adding a separate part.

The planned launcher is the **12 V, 3 A Heschen HS-1564B** variant. For that coil, the starting flyback part is a **Vishay SB560A**, a **5 A, 60 V axial Schottky diode**. Put it close to the coil with the **striped end** on fused **+12 V** and the plain end on the driver’s **switched return**. Confirm the coil label, pulse current and permissible on-time, then check the diode’s pulse and thermal ratings. A plain diode slows release. If the launcher needs a faster return, select a clamp with the driver and recheck the peak voltage. [Heschen coil variants](https://heschen.com/products/heschen-hs-1564b) · [Vishay SB560A datasheet](https://www.vishay.com/docs/88903/sb520a.pdf) · [TI solenoid driver guide](https://www.ti.com/lit/an/slvae59a/slvae59a.pdf)

### Wired-board view

[![Four-wire launcher flyback stripboard. Red IN goes to G2 and red OUT leaves A2. Black IN goes to G8 and black OUT leaves A8. The diode stripe faces C2. The flipped solder view shows all six joints and the separate view shows both 18 AWG links.](./media/test-bench-launcher-wired-boards.svg)](./media/test-bench-launcher-wired-boards.svg)

**Parts per board** · One **7 × 9** stripboard, one **SB560A** for the planned coil, two **18 AWG (0.82 mm²)** reinforcement links and four **18 AWG** leads. Solder the wires directly. There are zero separate plug connectors. The branch also needs a **5 A / 32 V DC** blade fuse and holder as a starting choice, a 3.3 V-compatible low-side driver rated for the coil, and the hardware cutoff described below.

| Wire | IN, from the bench | OUT, to the coil |
| --- | --- | --- |
| **Red +** | **G2** from fused supply positive | **A2** to coil positive |
| **Black −** | **G8** from the driver's switched output | **A8** to the other coil lead |

1. Use **2.54 mm stripboard** with the copper running along the rows. Leave it intact. Fit the diode with the **stripe at C2** and the plain end at **C8**. The SB560A leads are up to **1.32 mm** thick. Check the hole size at both pads. If you enlarge the holes, leave enough copper around each one for a sound solder joint.
2. Flip the board left to right. Fit an **18 AWG** link on each strip, joining **G2–C2–A2** and **G8–C8–A8**. Solder the diode and leads to the links at those points. Route thick leads around the edge as needed and anchor them so they cannot pull on the copper.
3. Connect the black IN wire to the driver’s **switched output**. The driver’s **GND** goes to supply negative and ESP ground, as shown in the schematic.

**Power-off checks** · Before fitting the diode, check **G2–A2** and **G8–A8** for continuity and **row 2 to row 8** for **OL**. With the diode fitted and the coil and driver disconnected, use diode mode. Red probe on **C8**, black on **C2** should show a forward drop (typically **0.2–0.5 V**, depending on the meter). Swap the probes and expect **OL**.

### Launcher pulse protection

| Protection | Starting requirement for the trial coil |
| --- | --- |
| **Hardware** | Put an independent pulse cutoff between **GPIO17** and the driver. Use an active-high 3.3 V command with a **10 kΩ pull-down** at the cutoff input. Require a fresh rising edge, switch off when the command drops and force off by **30 ms** if it stays high. Start with a **25 ms nominal** timeout and at least **1 s off** before rearming. Verify the driver stays off through boot, reset and loss of control power. |
| **Firmware** | Leave **Coil operation** on **Disabled** during setup. Once the hardware checks pass, use **Pulse only**, **10 ms normal pulse**, **20 ms hard limit** and **1,000 ms cooldown**. Set **PIN Safe** to **LOW** for the active-high cutoff input. Keep ESP arming and the heartbeat watchdog active. |

Verify pulse width, cutoff with the trigger held high, the off interval and reset behaviour on a test load with the coil disconnected. Confirm fuse, driver and supply ratings with the other bench loads running. Enable the real coil only after those checks and confirmation of the coil’s allowable pulse length and duty cycle. Use shorter limits if the fitted coil requires them. [Firmware coil safety](../../technical-notes/esp32-s3-firmware.md#coil-safety)

<span id="status-lamp-controller"></span>

<span id="previous-combined-design"></span>

## Archive · previous combined board

The [original schematic](./media/bench-interface-wiring-v1.png) and [solder-side drawing](./media/bench-interface-solder-v1.png) are historical references. Follow the stripboard drawings above for current assembly. The [status lamp controller](wiring.md#panel-status-indicators) is a separate module.
