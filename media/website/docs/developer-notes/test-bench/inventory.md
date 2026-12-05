# Inventory

Parts on hand for the Test Bench. P-codes match the [Components shopping list](shopping-list.md). INV codes identify additional stock. Where an exact model or rating is unclear, the table records what can be identified.

| Code | Name | What it does |
| --- | --- | --- |
| P05 | [Treedix 5 mm break-beam sensors](https://www.amazon.co.uk/dp/B0G51G8YKV) | An infrared emitter and receiver detect a ball when it interrupts the beam. |
| P06 | [Gebildet 12 mm high-head momentary pushbutton, blue LED](https://www.amazon.co.uk/dp/B088CNW12P?th=1) | Gives a momentary console input and has a separately powered blue indicator ring. |
| P07 | [PATIKIL yellow 22 mm panel lamps](https://www.amazon.co.uk/dp/B0FBGLDVNQ) | Show when the left and right flipper outputs are active. These are lamps without switch contacts. |
| P08 | [Freenove I²C LCD1602, single display](https://www.amazon.co.uk/dp/B0B76YGDV4?th=1) | Shows status text on two lines of 16 characters over an I²C connection. |
| P09 | [Tesfish WS2812B strip, 2 m and 120 LEDs](https://www.amazon.co.uk/dp/B0D5B5CGVX) | Provides individually addressable RGB pixels for perimeter and console lighting. |
| P15 | [VOLRANTISE 12/24 V to 5 V DC converter, advertised 10 A](https://www.amazon.co.uk/dp/B09WZ9DC9W) | Steps the bench supply down to 5 V for lighting, the display and sensors. |
| P16 | [JZK F5305S optocoupled MOSFET modules](https://www.amazon.co.uk/dp/B09SWRF88D) | Switch DC loads such as the yellow output lamps from a separate control input. |
| P17 | [Gebildet covered four-way blade-fuse box](https://www.amazon.co.uk/dp/B076P4LBSG) | Holds blade fuses to protect individual DC branches. |
| P19 | [PENGLIN SN74AHCT125N buffer, 10-pack](https://www.amazon.co.uk/dp/B0GKNSSDD7) | Buffers the ESP's 3.3 V pixel data and drives the LED strip with a 5 V logic signal. |
| P20 | [RUNCCI-YUN four-channel I²C level converters](https://www.amazon.co.uk/dp/B082F6BSB5) | Translate bidirectional signals between the ESP's 3.3 V I²C lines and the LCD's 5 V side. |
| P24 | [GeeekPi Pi 5 PD power board, 52Pi EP-0225](https://www.amazon.co.uk/dp/B0CYNV8YMV) | Powers the Raspberry Pi 5 over USB-C Power Delivery from the bench's DC supply. |
| P25 | [Gebildet flat-head metal LED indicators, multicolour, 3–9 V DC](https://www.amazon.co.uk/dp/B09L7X2KPP) | Show individual bench states with coloured lights on the console. |
| P26 | [Hailege PCA9685 16-channel PWM controller, two-board pack](https://www.amazon.co.uk/dp/B07Y9PTY12) | Receives I²C commands and generates independently adjustable PWM outputs for the panel indicators. |
| P28 | [AUCARAUTO UK mains to 12 V DC adapter](https://www.amazon.co.uk/dp/B0CYBNYB55) | Supplies 12 V DC from a UK mains outlet for the bench. |
| P34 | [Heschen HS-1564B push-pull solenoid](https://www.amazon.co.uk/dp/B09T32M2S6?th=1) | Moves a plunger through a 20 mm stroke when energised. A trial part for the ball launcher. |
| INV-01 | Innfeeltech 1N4007 rectifier diodes | Conduct mainly in one direction for rectification. The [1N4007 is a standard-recovery silicon rectifier](https://www.vishay.com/docs/88503/1n4001.pdf). |
| INV-02 | Innfeeltech IRF9540N P-channel power MOSFETs | Discrete TO-220 transistors for switching power, including high-side DC switching. See the [IRF9540N datasheet](https://www.infineon.com/part/IRF9540N). |
| INV-03 | Ceramic disc capacitor assortment | Provides small capacitance values for signal filtering, timing and bypassing. The full value list is obscured. |
| INV-04 | BOJACK 100 nF, 50 V ceramic capacitors, marked 104 | Bypass high-frequency noise near an IC's supply pins or filter signals. |
| INV-05 | HUAREW ceramic capacitor assortment, 10 values | Provides a range of capacitances for supply decoupling and signal filtering. |
| INV-06 | E-Projects 470 µF, 25 V radial electrolytic capacitors | Store charge to smooth a DC supply and help buffer short load changes. These capacitors are polarised. |
| INV-07 | HUAREW bipolar transistor assortment, 10 types | NPN and PNP transistors for small-signal switching and amplification. The label lists BC337, C1815, S8050, 2N2222, 2N2907, 2N3904, A1015, BC327, S8550 and 2N3906. The [2N2907 is PNP](https://www.onsemi.com/pub/Collateral/febfsfr2100_d015v1.pdf). |
| INV-08 | ELEGOO resistor assortment | Provides fixed resistance values for current limiting, voltage dividers and input pull-ups or pull-downs. |
| INV-09 | Youmile GY-45 accelerometer modules | Measure acceleration along three axes for motion and tilt sensing. The [GY-45 module reference](https://okystar.com/wp-content/uploads/2017/07/OKY3230.pdf) identifies the usual chip as the MMA8452Q. |
| INV-10 | Assorted pin headers and sockets | Add solderable, removable connections to prototyping boards and modules. Exact pitches and pin counts vary or are unverified. |
| INV-11 | Small pushbutton switches and coloured caps | Provide local manual inputs for prototypes. Exact switch models and contact arrangements are unverified. |
| INV-12 | Assorted through-hole indicator LEDs | Provide simple visual indicators. The exact sizes and electrical ratings are unverified. |
| INV-13 | Lever-clamp wire connectors | Join multiple wires using spring clamps. The brand, model and ratings are unverified. |
| INV-14 | Loose axial resistors | Limit current or set signal levels. Individual resistance values are unverified. |
| INV-15 | Individual 5 V addressable RGB LED boards | Add chainable pixels using pads marked DI, DO, 5 V and GND. The exact pixel IC is unverified. |
| INV-16 | Clear LED-strip mounting clips and screws | Hold LED strip against a mounting surface. The clip width and brand are unverified. |
| INV-17 | Assorted standoffs, nuts and washers | Space circuit boards away from their mounting surfaces and secure them. The kit's sizes and thread types are obscured. |
