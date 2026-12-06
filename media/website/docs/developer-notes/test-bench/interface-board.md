# Interface Boards

Prototype 4 uses small **2.54 mm stripboard** circuits you can build and test one at a time. Each drawing shows the wire connections on top and the copper strips underneath. A **black X** marks a hole where the copper must be cut.

<span id="single-soldered-interface-board"></span>
<span id="board-layout-and-fitted-parts"></span>
<span id="input-connections"></span>
<span id="pull-up-pull-down"></span>
<span id="wiring-diagram-and-harness"></span>
<span id="copper-side-links"></span>
<span id="mounting"></span>

## Five-channel pull-up / pull-down board

Use **9 × 9 hole stripboard** with the copper running along the numbered rows. Each channel has one row. The IN wire goes to the controller and the OUT wire goes to the button or driver. Two copies cover all ten buttons. Use another copy for the two lamp triggers if you want them on their own board.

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

With power off, disconnect the controller and check one channel. IN and OUT should have continuity. Between the signal and its selected rail, the meter should read about **4.7 kΩ** or **10 kΩ**, with the button released or driver disconnected.

Use the [bench GPIO plan](wiring.md#esp32-s3-gpio-assignments) to assign channels. **GPIO41 and GPIO42** read the black flipper buttons. **GPIO21 and GPIO47** command the yellow lamp drivers. Confirm that the drivers are active-high and stay off through startup and reset before applying lamp power.

## RGB strip interface

This board gives the **5 V addressable strip** a 5 V data signal from the ESP's 3.3 V output. It uses one channel of a **74AHCT125**. [TI datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf)

[![RGB strip hookup with labelled +5 V, GND and DATA at IN and OUT and a keyed three-pin output socket for the strip.](./media/test-bench-rgb-strip-hookup.svg)](./media/test-bench-rgb-strip-hookup.svg)

| Wire | IN | OUT at the three-pin socket |
| --- | --- | --- |
| Red **+5 V** | Fused 5 V, to **A13** | **K13** to **+5 V** |
| Black **GND** | Supply negative and ESP GND, to **A15** | **K15** to **GND** |
| **DATA** | ESP **GPIO18** to **A4** | **K12** to **DIN** |

The buffer, all three capacitors and the **330 Ω** data resistor fit on this board. Mount it near the first pixel. Fit a **keyed three-pin socket** that matches the LED strip plug and mount it at the edge of the board assembly. Wire its **+5 V**, **DATA** and **GND** contacts from **K13**, **K12** and **K15**. Check the strip plug’s pin order and use a connector rated for the strip’s full current. [LED wiring guidance](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices)

[![RGB buffer stripboard with all three capacitors fitted. C1 sits beside the chip. C2 and C3 are drawn as rectangles at the bottom, with separate leads visible at C13, C15, I13 and I15. The 330 Ω resistor sits between F10 and I12. Three short wires join the OUT pads to the keyed socket. The mirrored solder view shows the seven track cuts and solder joints.](./media/test-bench-rgb-strip-board.svg)](./media/test-bench-rgb-strip-board.svg)

1. Use **11 × 16 hole stripboard**. Cut the copper at **E3, E4, E5, E6, E7, E8 and E9**, each marked with a **black X**. With power off, check that the two halves of each cut row are separate before fitting the chip.
2. Fit the **74AHCT125** in **columns D and G**, notch toward row 2. Fit the **10 kΩ resistor at C4–C11** and **C1, the 100 nF capacitor, at H1–H2**. C1 has 2.54 mm between its holes. Fit the **330 Ω data resistor at F10–I12**.
3. Fit **C2** from **C13 (+)** to **C15 (−)** and **C3** from **I13 (+)** to **I15 (−)**. Point both stripes toward **row 15**. Check that each capacitor is up to **10 mm in diameter** and fits the **5.08 mm** spacing between its holes.
4. Underneath, solder a current-rated wire along row 13 at **A13, C13, E13, I13 and K13**. Do the same on row 15 at **A15, C15, E15, I15 and K15**. Solder IN and OUT directly to the links at their ends. Size the links, wires and fuse for the full LED strip current. Leave the copper strips intact.
5. Fit the insulated links on the component side. The **B5–B10** link brings buffered data to row 10, and the **330 Ω** resistor passes it to the OUT strip on row 12. Pins **6, 8 and 11** are left open.

| Wire links | Pairs of holes |
| --- | --- |
| **+5 V** | E13–A1, B1–B6, K1–K3, J3–J4, K4–K7 |
| **GND** | E15–A2, C2–A3, B2–B7, A7–A9, B9–B11, I2–I5, J5–J8 |
| **DATA OUT** | B5–B10 |

## LCD interface

The LCD can connect straight to the ESP **if its I²C interface supports 3.3 V logic and SDA and SCL idle at 3.3 V**. Check both lines with the display powered and its signal wires disconnected from the ESP.

If the LCD pulls the lines up to **5 V**, use the bidirectional [P20 level-shifter module](shopping-list.md#power-and-interfaces). The module contains the transistors that shift the voltage. Solder its two six-pin headers directly into **9 × 7 stripboard**, with **LV at column C** and **HV at column G**. Check that the two header rows on your module are **10.16 mm apart** before soldering. [Freenove LCD1602 reference](https://docs.freenove.com/projects/fnk0020/en/latest/fnk0020/codes/processing-lang/I2C-LCD1602.html) · [Espressif GPIO voltage tolerance](https://docs.espressif.com/projects/esp-faq/en/latest/esp-faq-en-master.pdf#page=268)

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

## Launcher coil driver and flyback protection

[![Wiring for a DC coil and low-side driver. The diode bridges the coil terminals, stripe toward fused DC positive. The other coil terminal connects to the driver's switched output. The ESP connects to the trigger input and shares ground with the driver and coil supply.](./media/test-bench-launcher-coil.svg)](./media/test-bench-launcher-coil.svg)

A DC solenoid produces a voltage spike when the driver switches it off. A **flyback diode** across the coil gives that current somewhere to go and protects the driver. If the chosen driver already provides a suitable clamp, check its instructions before adding a separate part.

For a plain DC solenoid on a low-side MOSFET driver, put the diode near the coil. Connect its **striped end (cathode)** to the coil's **fused DC positive** and its **unstriped end (anode)** to the coil's **switched return**. The reserved **GPIO17** signal goes to the driver’s trigger input. The ESP and driver share ground with the supply negative in this layout. Match these connections to the chosen driver’s terminals. A plain diode slows the solenoid's release. If the launcher needs a faster return, evaluate a clamp matched to the coil and driver. [TI solenoid driver guide](https://www.ti.com/lit/an/slvae59a/slvae59a.pdf)

### Wired-board view

[![Four-wire launcher flyback stripboard. Red IN goes to G2 and red OUT leaves A2. Black IN goes to G8 and black OUT leaves A8. The diode stripe faces C2. The flipped solder view shows both copper strips and all six joints.](./media/test-bench-launcher-wired-boards.svg)](./media/test-bench-launcher-wired-boards.svg)

| Wire | IN, from the bench | OUT, to the coil |
| --- | --- | --- |
| **Red +** | **G2** from fused supply positive | **A2** to coil positive |
| **Black −** | **G8** from the driver's switched output | **A8** to the other coil lead |

1. Use a **7 × 9 piece of 2.54 mm stripboard** with the copper running along the rows. Fit the diode with the **stripe at C2** and the plain end at **C8**. Leave the copper intact. Rows 2 and 8 are already separate.
2. Turn the board over left to right. Solder the two red wires and striped diode lead at **G2, A2 and C2**. Solder the two black wires and plain diode lead at **G8, A8 and C8**. Each set of three joints shares its own copper strip.
3. Check that the strips and solder joints can carry the measured coil current. If the stripboard rating is too low or unknown, use current-rated wire to bridge the three joints on each row.

The **black − wire is the switched coil return**. The driver's **GND** and the supply negative connect as shown in the schematic above.

The launcher branch is **planned**. Select the driver, fuse and suppression parts after checking the larger coil's voltage, current and pulse duty. Keep the coil disconnected until those ratings and off-state behaviour are verified. The yellow indicator lamps use their existing lamp drivers.

<span id="status-lamp-controller"></span>

## Previous combined design

The [original schematic](./media/bench-interface-wiring-v1.png) and [solder-side drawing](./media/bench-interface-solder-v1.png) document the earlier single-board layout. The [status lamp controller](wiring.md#panel-status-indicators) is a separate module.
