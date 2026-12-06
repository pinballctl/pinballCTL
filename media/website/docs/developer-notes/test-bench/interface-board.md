# Interface Boards

Prototype 4 splits the original combined perfboard into small circuits you can build and test one at a time. Start with the button inputs, then add the RGB strip, display and launcher as needed.

<span id="single-soldered-interface-board"></span>
<span id="board-layout-and-fitted-parts"></span>
<span id="input-connections"></span>
<span id="pull-up-pull-down"></span>
<span id="wiring-diagram-and-harness"></span>
<span id="copper-side-links"></span>
<span id="mounting"></span>

## Five-channel pull-up / pull-down board

One **11 × 8 hole** section of **2.54 mm isolated-pad perfboard** gives you five independent signal channels. Each channel has a controller connection and a device connection. They are joined together, with one resistor branching off to set the signal's idle state. Make two copies for the ten buttons. Use another copy if you want the two flipper-indicator triggers on their own board.

[![Five-channel perfboard layout with the component side above and the mirrored solder side below. Channel 1 shows a pull-up and channel 5 shows a pull-down.](./media/test-bench-pull-board-5-channel.svg)](./media/test-bench-pull-board-5-channel.svg)

| Use | Resistor | Select one rail per channel |
| --- | --- | --- |
| Button input | 4.7 kΩ | Jumper row 3 to **row 1 (3.3 V)**. Released reads HIGH. The normally-open switch joins the signal to GND when pressed, so pressed reads LOW. |
| Active-high lamp trigger | 10 kΩ | Jumper row 3 to **row 2 (GND)**. The driver trigger stays LOW while the ESP output is undriven. |

1. Connect **K1** to ESP **3V3** and **K2** to common **GND**. Join the marked pads on each rail with insulated wire.
2. In each used column (**B, D, F, H, J**), fit the resistor from **row 3 to row 6**. Add the matching rail jumper underneath. The pull-up jumper passes over row 2 without touching it.
3. Link **rows 6, 7 and 8** within that column. Connect **row 7** to the controller and **row 8** to the switch's **NO** contact or the driver's trigger input. Button **COM** contacts and lamp driver control returns go to common GND. Leave unused channels open.
4. With power off and the controller disconnected, meter one channel before wiring the rest. Check continuity from row 7 to row 8 and the fitted resistance from row 7 to its selected rail, with the switch released or driver disconnected.

Use the [bench GPIO plan](wiring.md#esp32-s3-gpio-assignments) to assign channels. The two black flipper buttons go to **GPIO41 and GPIO42** as inputs. The two yellow lamp triggers come from **GPIO21 and GPIO47** as outputs. Confirm the driver modules are active-high and stay off through startup and reset before applying lamp power.

## RGB strip interface

This board does one job. It gives the **5 V addressable strip** a 5 V data signal from the ESP's 3.3 V output. Use one channel of a **74AHCT125** ([TI datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf)).

[![RGB strip hookup with labelled +5 V, GND and DATA at the IN and OUT connections, and the wiring to the first pixel.](./media/test-bench-rgb-strip-hookup.svg)](./media/test-bench-rgb-strip-hookup.svg)

At **IN**, connect fused **+5 V**, **GND (−)** from the supply and ESP, and **DATA** from ESP GPIO18. At **OUT**, connect the strip's **+5 V**, **GND (−)** and **DIN**. Run strip power and ground through external splices. Take a small +5 V lead from the positive splice to **J2** and a small ground lead from the ground splice to **B2**. Put the **330 Ω** resistor in the OUT data wire near the first pixel.

[![RGB strip interface on 10 × 10 isolated-pad perfboard. The component view shows the buffer, R1 and the bypass capacitor. The mirrored solder view identifies the jumper wires and both separate resistor joints.](./media/test-bench-rgb-strip-board.svg)](./media/test-bench-rgb-strip-board.svg)

Fit the chip with its notch toward row 2. Fit **R1 (10 kΩ)** between **A4 and A8** on top and solder its two leads underneath. **Leave a gap between A4 and A8 on the solder side.** A4 joins the blue data-input wire, and A8 joins ground. The nearby vertical ground wire runs along **column B**. Use insulated wire for the links underneath.

| Connect | To |
| --- | --- |
| ESP GPIO18 | Buffer pin **2 (1A)**, with **10 kΩ** from this pin to GND to hold data low when undriven |
| Buffer pin **3 (1Y)** | First pixel **DIN**, through **330 Ω** near the pixel, with a ground wire alongside data |
| Fused **5V_LED** and common GND | Buffer pins **14 (VCC)** and **7 (GND)**, with **100 nF** across those pins close to the chip |
| Enable and spare channels | Pin **1** to GND. Pins **4, 10, 13** to 5V_LED to disable spare channels, pins **5, 9, 12** to GND, and spare outputs **6, 8, 11** left open |

Feed strip power from the fused lighting distribution. Connect the two **470 µF / 16 V** capacitors in parallel across 5V_LED and GND near the first pixel, with both negative stripes toward GND. [LED wiring guidance](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices)

## LCD interface

The LCD can connect straight to the ESP **if its I²C interface is specified for 3.3 V logic and SDA and SCL idle at 3.3 V**. Check both lines with the display powered and its signal wires disconnected from the ESP. A working display only confirms communication. The idle voltage tells you whether the pull-ups are safe for the ESP.

For a **5 V LCD with SDA/SCL pulled up to 5 V**, use a small **bidirectional I²C level-shifter module**. Connect its low side to ESP **3V3**, **GPIO12 (SDA)** and **GPIO13 (SCL)**, and its high side to the LCD's **5 V**, **SDA** and **SCL**. Both sides share GND. This can be a ready-made breakout by itself. The MCP23017 and PCA9685 stay on the 3.3 V bus. [Freenove LCD1602 reference](https://docs.freenove.com/projects/fnk0020/en/latest/fnk0020/codes/processing-lang/I2C-LCD1602.html) · [Espressif GPIO voltage tolerance](https://docs.espressif.com/projects/esp-faq/en/latest/esp-faq-en-master.pdf#page=268)

## Launcher coil driver and flyback protection

[![Wiring for a DC coil and low-side driver. The diode bridges the coil terminals, stripe toward fused DC positive. The other coil terminal connects to the driver's switched output. The ESP connects to the trigger input and shares ground with the driver and coil supply.](./media/test-bench-launcher-coil.svg)](./media/test-bench-launcher-coil.svg)

A DC solenoid produces a voltage spike when the driver switches it off. A **flyback diode** across the coil gives that current somewhere to go and protects the driver. If the chosen driver already provides a suitable clamp, check its instructions before adding a separate part.

For a plain DC solenoid on a low-side MOSFET driver, put the diode near the coil. Connect its **striped end (cathode)** to the coil's **fused DC positive** and its **unstriped end (anode)** to the coil's **switched return**. The reserved **GPIO17** signal goes to the driver’s trigger input. The ESP and driver share ground with the supply negative in this layout. Match these connections to the chosen driver’s terminals. A plain diode slows the solenoid's release. If the launcher needs a faster return, evaluate a clamp matched to the coil and driver. [TI solenoid driver guide](https://www.ti.com/lit/an/slvae59a/slvae59a.pdf)

### Wired-board view

[![Launcher flyback stripboard. Red IN is fused positive and red OUT goes to coil positive. Black IN comes from the driver's switched output and black OUT goes to coil negative. The component and solder views mark the diode stripe at C2 and the plain end at C8.](./media/test-bench-launcher-wired-boards.svg)](./media/test-bench-launcher-wired-boards.svg)

| Wire | IN, from the bench | OUT, to the coil |
| --- | --- | --- |
| **Red +** | Fused coil supply positive | Coil positive |
| **Black −** | Driver's **switched output** | Other coil lead |

1. Use a **7 × 9 piece of 2.54 mm stripboard** with the copper running along the rows. Fit the diode with the **stripe at C2** and the plain end at **C8**. Check that the diode fits the **15.24 mm** lead spacing. Leave the copper intact. Rows 2 and 8 are already separate strips.
2. Flip the board left to right. Solder the **red pigtail directly to the diode lead at C2** and the **black pigtail directly to the diode lead at C8**. Secure both wires near the board so they cannot pull on the solder joints.
3. Fit the **two current-rated splices** next to the stripboard. The positive splice joins **red IN, red OUT, and the C2 pigtail**. The return splice joins **black IN, black OUT, and the C8 pigtail**. The coil's main current uses the splices and wire, with the diode connected across them.

The **black − connection is the switched coil return**. The driver's **GND** and the supply negative connect as shown in the schematic above.

The launcher branch is **planned**. Select the driver, fuse and suppression parts after checking the larger coil's voltage, current and pulse duty. Keep the coil disconnected until those ratings and off-state behaviour are verified. The yellow indicator lamps use their existing lamp drivers.

<span id="status-lamp-controller"></span>

## Previous combined design

The [original schematic](./media/bench-interface-wiring-v1.png) and [solder-side drawing](./media/bench-interface-solder-v1.png) document the earlier single-board layout. The [status lamp controller](wiring.md#panel-status-indicators) is a separate module.
