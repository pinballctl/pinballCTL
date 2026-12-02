# Wiring

The wiring diagrams cover the external DC supply, controller, console and sensors. Use the [Interface board](interface-board.md) pad tables for the connections on the perfboard. Dashed branches show proposed or optional connections.

<span id="overhead-wiring-loom"></span>

## Complete wiring diagram

[![Single illustrated wiring diagram with the power inlet on the left, separate fused rails, and individual wires running to the illustrated component terminals.](./media/test-bench-wiring-complete.webp)](./media/test-bench-wiring-complete.webp)

Open the image at full size to trace the wiring. Start at the AUCARAUTO adapter in the upper left and follow the Anderson inlet, fuses and converters to the seven distribution rails. Each take-off line represents one conductor. Filled dots join wires. Crossings with gaps remain separate. The two perfboard insets show the fitted parts and internal solder-side connections.

ESP terminal labels identify functions until GPIO numbers are assigned in the firmware manifest. The distribution rails show electrical nodes; the physical splitter and terminal layout still needs verifying. Optional pull-ups and the proposed magnet, launcher and servo connections use dashed lines. The actuator branches stay open until the parts, protection and controls are verified.

## Illustrated wiring diagrams

### Power and distribution

[![Illustrated wiring diagram showing the 12 V supply, Anderson disconnect and fuses from left to right, followed by separate conversion and load branches.](./media/test-bench-wiring-power.webp)](./media/test-bench-wiring-power.webp)

Follow the input from the **AUCARAUTO adapter** through the **Anderson disconnect**, **main fuse** and **four-way branch fuse block**. Each row shows one branch. The 5 V converter has separate fuses for lighting and logic. GND labels refer to the common DC return. Open circles mark terminals and filled dots mark junctions.

The dashed branch reserves space for the **KK-P20/15 trap magnet**. The proposed switch is a third JZK F5305S module. Keep the branch open until its electrical suitability, fuse, inductive suppression, control and duty limit are verified. The Prototype 2 launcher and route servo still need electrical parts, supplies and control assignments.

<span id="power-and-host-connections"></span>
<span id="single-power-inlet"></span>

The external 12 V adapter connects to the Anderson inlet through a removable car-socket pigtail. Select the pigtail, conductors and fuses for the verified load and connector ratings. The main fuse feeds the Pi converter, the lighting and logic converter, and the 12 V indicator branch. A fourth position is reserved for the proposed magnet. Lighting and logic use separately fused 5 V feeds with a common ground.

<span id="pi-power-board"></span>
<span id="usb-connection"></span>

The Pi power board takes protected 12 V at its VIN pads and powers the Pi through USB-C. A data-capable USB cable from the Pi or development host connects to the ESP serial/programming port and powers the ESP. Keep the Pi supply, fused lighting and logic feeds, and USB VBUS separate.

### Signals and loads

[![Illustrated wiring diagram with separate rows for break-beams, illuminated buttons, LCD, addressable LEDs, status lamps and yellow output lamps.](./media/test-bench-wiring-signals.webp)](./media/test-bench-wiring-signals.webp)

Open either diagram to zoom. Each row shows the route from the **ESP32-S3 breakout** through any interface or driver to the device. Repeated devices share an illustration, with individual channels called out. Power and return labels refer to the first diagram. For assembly, match terminal markings on the actual parts and use the [interface board’s pad tables](interface-board.md#wiring-diagram-and-harness). ESP GPIO assignments follow the firmware manifest.

## Wire-by-wire connections

Each line below names both ends of one conductor or factory-assembled cable. A distribution node is a named electrical junction. The physical splitter layout and spare terminal allocation still need checking on the carrier. USB, the adapter’s mains lead, the Pi cooler lead and internal strip copper remain factory assemblies.

### Supply and distribution

[![Point-to-point diagram for the adapter, Anderson inlet, main fuse, four-way block, Pi and 5 V distribution.](./media/test-bench-wires-supply.webp)](./media/test-bench-wires-supply.webp)

Verify that the converter returns share the required common DC reference. If the converter is isolated, establish the output-side ground bond at the intended distribution point. The 5 V lighting return runs back to the converter. Use terminals and splices rated for the conductors and current.

### Eight sensor pairs

[![Five device leads per break-beam pair, showing every emitter and receiver power and return wire, each signal, and conditional external pull-ups.](./media/test-bench-wires-sensors.webp)](./media/test-bench-wires-sensors.webp)

### Ten illuminated buttons

[![Individual switch inputs, interface-board pads, daisy-chained contact returns and separate ring supply and return leads for all ten buttons.](./media/test-bench-wires-buttons.webp)](./media/test-bench-wires-buttons.webp)

### Display and addressable pixels

[![Every external wire for display and interface-board power, both I²C sides, both perimeter power feeds and the two console strip links.](./media/test-bench-wires-lcd-pixels.webp)](./media/test-bench-wires-lcd-pixels.webp)

The [component and copper-side drawings](interface-board.md#board-layout-and-fitted-parts) cover each internal perfboard connection.

### Ten fixed-colour status lamps

[![Separate 5 V lead and PCA9685 signal terminal for each status lamp, plus the four controller leads.](./media/test-bench-wires-indicators.webp)](./media/test-bench-wires-indicators.webp)

LED0–LED9 are proposed channel assignments in physical lamp order. Match them to the final panel configuration. Confirm open-drain mode, lamp current and power-on behaviour on the fitted module. [PCA9685 datasheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)

### Switched lamps and planned actuators

[![F5305S terminal layout with each supply, trigger and output lead for both yellow lamps, and dashed proposed wires for the trap magnet and unselected actuators.](./media/test-bench-wires-switched.webp)](./media/test-bench-wires-switched.webp)

The selected JZK F5305S is an optocoupled MOSFET switch. The labelled product drawing identifies **DC+ / DC−** as the supply pair and **OUT+ / OUT−** as the load pair. Verify the trigger-side polarity, 3.3 V operation and power-up OFF state on the fitted module. [Labelled F5305S terminal reference](https://m.media-amazon.com/images/I/61LcQgEhVPL._AC_SL1111_.jpg)

A third F5305S is proposed for the trap. Its diagram shows both magnet leads and the intended suppression connection across the load. The branch remains open until the suppression device and orientation, measured load and duty, fuse, controller output and startup OFF behaviour are verified. The launcher and route servo still need their electrical parts and control assignments.

## Lighting and electrical connections

### Direct sensor connections

Eight break-beam pairs connect to **eight ESP inputs**. The sensors are listed as [P05 in the shopping list](shopping-list.md#sensors-controls-and-lighting).

| Connection | Wiring |
| --- | --- |
| Emitter | Red → protected **5 V logic supply**; black → common ground. |
| Receiver power | Red → the same **5 V logic supply**; black → common ground. |
| Receiver signal | White → ESP input with a **3.3 V pull-up**; requires verified **0–3.3 V compatibility**. |

Wire identification and signal voltage are checked with the ESP disconnected. The signal must stay within **0–3.3 V**, including startup. An output that drives or pulls up to 5 V requires a level interface; ESP inputs must not be pulled up to 5 V.

Separate transitions between touching balls determine the beam alignment and debounce setting. Sensor power comes from the supply rail, not a GPIO.

### Flipper inputs and coil-output lamps

Each flipper has a blue input button and a separate yellow output lamp.

| Path | Connection |
| --- | --- |
| Button | Normally-open contacts → ESP input and ground through the [interface board](interface-board.md#input-connections). |
| Yellow lamp | ESP output → MOSFET control input; protected **12 V** → the module's labelled lamp-load terminals. |
| Blue button ring | Separate, steady **12 V** backlight supply, electrically separate from the switch contacts. |

Each yellow lamp has its own MOSFET. The control circuit requires the correct input polarity and an OFF state during boot/reset. ESP arming, watchdog and pulse limits remain active. The lamps show output activity; they do not reproduce real coil current, flyback or pulse timing.

### LED strip and signal interfaces

| Strip section | Pixels | Nominal length |
| --- | ---: | ---: |
| Continuous perimeter | 89 | 1.483 m |
| Console status row | 6 | 100 mm |
| Console key-light row | 6 | 100 mm |
| Total | **101** | **1.683 m** |

The 2 m roll leaves 19 spare pixels. The power budget allows **102 pixels** for final fitting.

The perimeter strip runs inside the walls at **z≈110**, with its feed gap on the right near **y=285**. Pixels and factory joins sit clear of bends. Retained leads run down the right wall through the console passage. Power enters at the start and roughly opposite side; data chains from the perimeter to the two console rows.

| Interface | Connection |
| --- | --- |
| **74AHCT125** buffer | ESP 3.3 V LED data → 5 V strip data, through **330 Ω**. One channel serves the chained strip. |
| **Bidirectional I²C level shifter** | ESP SDA/SCL at 3.3 V ↔ LCD SDA/SCL at 5 V. |

The [interface-board drawings](interface-board.md#board-layout-and-fitted-parts) show component pinouts, unused-input connections and decoupling. LCD configuration must match the display's I²C address and driver.

### Panel status indicators

The ten fixed-colour [P25 indicators](shopping-list.md#additional-panel-status-indicators) use one [P26 controller](shopping-list.md#additional-panel-status-indicators), with six channels spare. The circuit uses **5 V lamps**, **3.3 V I²C logic** and open-drain outputs.

Lamp current must remain within the controller's output ratings; resistors or a separate driver stage are required where it exceeds those ratings. I²C pull-ups stay at **3.3 V**, with a common ground.
