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

This board takes **+5 V, GND and ESP DATA** through a keyed three-pin IN connector. A second keyed three-pin connector plugs into the LED strip. The **74AHCT125**, both resistors and all three capacitors fit on the stripboard. Mount the assembly near the first pixel. [TI datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf) · [LED wiring guidance](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices)

[![RGB buffer with three-pin IN and OUT connectors for +5 V, GND and DATA.](./media/test-bench-rgb-strip-hookup.svg)](./media/test-bench-rgb-strip-hookup.svg)

| Wire | IN connector to board | Board to OUT connector |
| --- | --- | --- |
| Red **+5 V** | Fused 5 V to **A13** | **K13** to strip +5 V |
| Black **GND** | Supply negative and ESP GND to **A15** | **K15** to strip GND |
| **DATA** | ESP **GPIO18** to **A14** | **K14** to strip DIN |

The connectors sit directly on the board at **A13–A15 (IN)** and **K13–K15 (OUT)**. Each uses three consecutive holes at **2.54 mm pitch**. Match the OUT connector to your strip’s plug and check the plug’s pin order before wiring. Choose connectors and power wiring rated for the full strip current, and fuse the supply to suit.

[![RGB stripboard assembly with all components and both connectors. The next view shows every top-side jumper. The last view shows the flipped copper side with eight cuts, two underside data links and each solder joint marked.](./media/test-bench-rgb-strip-board.svg)](./media/test-bench-rgb-strip-board.svg)

1. Cut **11 × 16 holes** from 2.54 mm stripboard, with the copper running along the rows. Make eight track cuts at **E3–E9** and **E14**. The cut at E14 separates the IN and OUT data contacts. With power off, check that the left and right halves of each cut strip are separate.
2. Fit the **74AHCT125** in **D3–D9 and G3–G9**, notch toward row 2. Fit the other parts using the table below. Match the stripes on C2 and C3 to the negative holes on row 15.
3. Fit the insulated top-side jumpers shown in the second view. The red **F13–K3** jumper carries +5 V from the input strip to **chip pin 14**. The blue-green **B5–B10** jumper carries buffered data to the 330 Ω resistor.
4. Underneath, fit two insulated data links. **A14–A4** brings IN to the buffer. **K12–J14** takes buffered data from the resistor’s output strip to the OUT connector. Keep the insulation intact between the ends.
5. Underneath, solder current-rated wire links across the marked joints on **rows 13 and 15**. Solder the power pins of both connectors directly to the ends of these links. Secure the board so plugging and unplugging cannot pull on the solder joints.

| Part | Fit between |
| --- | --- |
| **R1** · 10 kΩ | **C4–C11** |
| **R2** · 330 Ω | **F10–I12** |
| **C1** · 100 nF | **H3–H4**, 2.54 mm spacing |
| **C2** · 470 µF / 16 V | **D13 (+)** to **D15 (−)** |
| **C3** · 470 µF / 16 V | **H13 (+)** to **H15 (−)** |

Check that C2 and C3 fit between the connectors before soldering. The drawing allows for bodies up to **10 mm in diameter** and **5.08 mm** between their leads. The chip uses one buffer channel. The jumper layout holds the spare inputs low, and outputs **6, 8 and 11** are left open.

| Top-side jumper | Hole pairs |
| --- | --- |
| **+5 V** | F13–K3 |
| **GND, left of chip** | B3–B6, C6–C7, B7–B9, C9–B11, A11–F15 |
| **GND, right of chip** | I4–I5, J5–J7, I7–I8, K8–D11 |
| **DATA** | B5–B10 |

Before fitting the chip, check that OUT +5 V and GND match the IN contacts, that **K3** connects to IN +5 V, and that the two DATA contacts are separate. Check for a short between +5 V and GND before powering the board.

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
