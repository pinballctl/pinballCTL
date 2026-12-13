# Wiring

The wiring diagrams cover the external DC supply, controller, console and sensors. Use [Interface Boards](interface-board.md) for the modular build. The overview drawings show the earlier combined perfboard and retain its original pad labels. Dashed branches show proposed or optional connections.

<span id="overhead-wiring-loom"></span>

## Complete wiring diagram

**Historical overview** · The two board insets show the retired combined perfboard. Follow [Interface Boards](interface-board.md) for current board assembly.

[![Single illustrated wiring diagram with the power inlet on the left, separate fused rails, and individual wires running to the illustrated component terminals.](./media/test-bench-wiring-complete.webp)](./media/test-bench-wiring-complete.webp)

Open the image at full size to trace the wiring. Start at the 12 V PSU in the upper left and follow the panel disconnect, fuses and converters to the seven distribution rails. Each take-off line represents one conductor. Filled dots join wires. Crossings with gaps remain separate. The two perfboard insets show the fitted parts and internal solder-side connections.

ESP terminal labels show the [GPIO plan for the Freenove Lite board](#esp32-s3-gpio-assignments). The distribution rails show electrical nodes. Verify the physical splitter and terminal layout. Dashed lines show optional pull-ups and the proposed expander and actuator connections. The actuator branches stay open until the parts, protection and controls are verified.

### Top-down routing layout

[![Top-down test-bench wiring layout showing the power rails, controllers, display, one break-beam pair, lamps and ten illuminated buttons.](./media/test-bench-wiring-layout.webp)](./media/test-bench-wiring-layout.webp)

Open the image at full size to follow the wire routes across the bench. This planning view shows one break-beam pair and six status indicators. Use the [wire-by-wire connections](#wire-by-wire-connections) and [Interface Boards](interface-board.md) for the full set of connections.

## ESP32-WROOM-32 USB bring-up

The classic ESP32-WROOM-32 is a secondary firmware target for an unwired bench. Start with USB only, then check live identity, heartbeat and LittleFS in [ESPLink](../../user-guide/esplink.md). The build fits the 4 MiB flash layout. Flashing, live identity, heartbeats and LittleFS were verified over USB. Switches, outputs, rules and lighting still need bench validation. See [supported ESP32 controllers](../../developer-guide/hardware-compatibility.md#supported-esp32-controllers).

The WROOM-32 profile exposes a conservative set of direct GPIOs. The S3 bench map below uses pins that are reserved for flash or unavailable on the classic ESP32. The current MCP23017 wiring uses GPIO12 for SDA, which is a boot strapping pin on the WROOM-32. The WROOM-32 firmware leaves that expander unavailable until a suitable bus and wiring are validated. Before connecting outputs, verify your exact board and breakout terminal mapping. [Espressif boot mode guidance](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html)

## ESP32-S3 GPIO assignments

Use this plan for the **Freenove ESP32-S3-WROOM Lite FNK0099K**, listed as 16 MB flash and 8 MB PSRAM, on the **FNK0091 breakout**. Match the GPIO number to the breakout’s **S** terminal. Use the direct GPIO rows for the Hardware mapping. The expander wiring and reserved actuator controls describe the test-bench build. [Freenove Lite pinout](https://github.com/Freenove/Freenove_ESP32_S3_WROOM_Board_Lite/blob/main/ESP32S3_Lite_Pinout.png) · [FNK0091 breakout terminal guide](https://docs.freenove.com/projects/fnk0091/en/latest/fnk0091/codes/tutorial/0_ESP32_ESP32S3%28Important%29.html)

| Function | Controller terminal | Connection |
| --- | --- | --- |
| Trough T1 | 4 | Receiver OUT |
| Trough T2 | 5 | Receiver OUT |
| Trough T3 | 6 | Receiver OUT |
| Ready | 7 | Receiver OUT |
| Onfield | 8 | Receiver OUT |
| Bump 1 sensor | 9 | Receiver OUT |
| Bump 2 sensor | 10 | Receiver OUT |
| Drain | 11 | Receiver OUT |
| I²C SDA | 12 | 3.3 V I²C bus SDA for LCD interface, PCA9685 and proposed expander |
| I²C SCL | 13 | 3.3 V I²C bus SCL for LCD interface, PCA9685 and proposed expander |
| Start · BTN01 | 14 | Pull-up channel |
| Fire · BTN02 | 15 | Pull-up channel |
| Lock · BTN03 | Expander GPA0 | Pull-up channel |
| Ramp · BTN04 | Expander GPA1 | Pull-up channel |
| Orbit · BTN05 | Expander GPA2 | Pull-up channel |
| Target · BTN06 | 38 | Pull-up channel |
| Bump 1 manual trigger · BTN07 | 39 | Pull-up channel |
| Bump 2 manual trigger · BTN08 | 40 | Pull-up channel |
| Left flipper button · BTN09 | 41 | Pull-up channel |
| Right flipper button · BTN10 | 42 | Pull-up channel |
| Addressable LED data | 18 | 74AHCT125 input on the RGB strip interface |
| Left yellow lamp trigger | 21 | Left F5305S trigger with 10 kΩ pull-down |
| Right yellow lamp trigger | 47 | Right F5305S trigger with 10 kΩ pull-down |
| Trap magnet trigger | 16 · reserved | Driver trigger input, pending OFF-state and protection checks |
| Launcher trigger | 17 · reserved | Independent pulse cutoff, then driver trigger. [Launcher pulse protection](interface-board.md#launcher-pulse-protection). |
| Route servo PWM | 1 · reserved | Servo signal interface, pending supply and signal-level selection |

- GPIO39–GPIO42 use the Lite board’s external JTAG pins as button inputs. Leave external GPIO JTAG unused with this map. Keep GPIO19/20 for native USB and GPIO43/44 for the serial/programming interface.
- The map excludes GPIO0/3/45/46 for boot strapping, GPIO26–37 for the memory bus or unavailable headers, GPIO2 for the onboard indicator and GPIO48 for the onboard RGB LED. GPIO18 is on the buffered pixel input because Espressif documents a power-up glitch on that pin. Confirm that the lamp drivers remain OFF through power-up and reset before testing with 12 V applied. [Espressif ESP32-S3 hardware design guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)
- The PCA9685 shares the 3.3 V I²C bus electrically. Its status-lamp outputs still need firmware support.

<span id="planned-i2c-button-expander"></span>

### I²C button expander

Move **Lock, Ramp and Orbit** to GPA0–GPA2 of a **3.3 V MCP23017 breakout** at 7-bit address `0x20`. The reference breakout marks those input pins `A0`–`A2`. Its address selections are marked separately as `D0`–`D2`. Leave the address jumpers open for `0x20`. Connect VIN to ESP 3V3, GND to common ground, SDA to GPIO12 and SCL to GPIO13 on the 3.3 V side of the LCD level shifter. Confirm the combined pull-ups and that the bus addresses are distinct. Firmware polls the inputs, so the interrupt outputs remain open. Leave GPA7 and GPB7 disconnected. The firmware holds those two reserved pins low to avoid the input erratum. [MCP23017 datasheet](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP23017-Data-Sheet-DS20001952.pdf) · [Reference breakout pinout](https://learn.adafruit.com/adafruit-mcp23017-i2c-gpio-expander/pinouts)

Use the [five-channel stripboard](interface-board.md#pull-up-pull-down) for the pull-ups and keep the switch contact return common. Move only the three controller-side wires from ESP GPIO16, GPIO17 and GPIO1 to the expander. The eight break-beams, Fire and both flipper buttons stay on direct inputs. The three actuator outputs stay disconnected during input bring-up.

With the updated Pi app and ESP32 firmware installed, refresh **Hardware**. In the `EXP_I2C0_ADDR20` group set **A0**, **A1** and **A2** to **Button**, leave the driver at **Default**, and set the idle level to **High**. Name them Lock, Ramp and Orbit. Clear their former GPIO button mappings. Save and run **Hardware Sync**, then use **Hardware Test** to check each input. Update any Rules referencing the old GPIO sources and run **Rules Sync**.

The expander is polled every 5 ms and uses the same debounce and gesture handling as direct inputs. Hardware shows the optional channel list even when the chip is disconnected. A failed read makes the mapped inputs unavailable. Firmware cancels existing gestures, releases held outputs controlled by the affected sources, and waits for each button to return to idle before accepting a fresh press.

The three reserved GPIOs are **logic signals**. GPIO16 and GPIO17 require verified actuator drivers and inactive boot/reset behaviour. GPIO1 is reserved for the servo signal interface. Verify logic levels and provide a separately regulated servo supply with common signal ground. The actuator branches remain open pending firmware integration and hardware checks.

## Illustrated wiring diagrams

### Power and distribution

[![Illustrated wiring diagram showing the 12 V supply, Anderson disconnect and fuses from left to right, followed by separate conversion and load branches.](./media/test-bench-wiring-power.webp)](./media/test-bench-wiring-power.webp)

Follow the input from the **AUCARAUTO adapter** through the **Anderson disconnect**, **main fuse** and **four-way branch fuse block**. Each row shows one branch. The 5 V converter has separate fuses for lighting and logic. GND labels refer to the common DC return. Open circles mark terminals and filled dots mark junctions.

The dashed branch reserves space for the **KK-P20/15 trap magnet**. The proposed switch is a third JZK F5305S module. Keep the branch open until its electrical suitability, fuse, inductive suppression, control and duty limit are verified. The Prototype 3 launcher and route servo have reserved control GPIOs. Their electrical parts and supplies are pending.

<span id="power-and-host-connections"></span>
<span id="single-power-inlet"></span>

The Prototype 4 FreeCAD model has a trial **42 × 22 mm** opening for the Sentorise panel bracket through the left wooden wall and its MDF liner. The centre is **65 mm from the outside rear face** and **54 mm above the outside bottom**. The opening clears the removable floor by **27 mm** and the nearest playfield underside by about **4.3 mm**. With the playfield lifted out, the bare floor clears a 50 mm deep bracket envelope by lifting and tilting the edge opposite the inlet first. The **12 V power inlet setup** sheet makes the opening and position editable. Check the supplied bracket, LCD clearance and wire bends before cutting, and test removal with the electronics fitted. Transfer the screw holes from the flange. [Sentorise bracket dimensions](https://uk.sentorise.com/products/anderson-quick-connector)

The plan shows the external PSU’s 12 V DC lead going directly to the cable half of the Anderson disconnect, replacing the factory DC socket. The factory mains lead stays intact. Verify DC polarity, contact fit, strain relief and fuse ratings against the actual parts before assembly. The main fuse feeds the Pi converter, the lighting and logic converter, and the 12 V indicator branch. A fourth position is reserved for the proposed magnet. Lighting and logic use separately fused 5 V feeds with a common ground.

<span id="pi-power-board"></span>
<span id="usb-connection"></span>

The Pi power board takes protected 12 V at its VIN pads and powers the Pi through USB-C. A data-capable USB cable from the Pi or development host connects to the ESP serial/programming port and powers the ESP. Keep the Pi supply, fused lighting and logic feeds, and USB VBUS separate.

### Main 12 V fuse

For the initial bench with the actuator branches disconnected, use a **red 10 A standard ATO/ATC blade fuse** from the [P18 kit](shopping-list.md#power-and-interfaces). Place it in the positive 12 V DC feed near the power inlet and keep the unfused wiring short and protected. Each outgoing branch retains its own fuse.

- **Main fuse in the four-way box:** with power disconnected, wires disconnected and fuses removed, check with a meter that the slots are electrically independent. Feed 12 V positive to one terminal of slot 1. Connect the opposite terminal of slot 1 to the three branch inputs through an insulated distribution connector rated for the combined load. Fit the 10 A fuse in slot 1 and use slots 2–4 for the Pi converter, 5 V converter and 12 V indicators. This uses all four slots.
- **Separate main holder:** use a capped holder from the kit upstream of the four-way box, as shown in the diagrams. This leaves one slot available for the planned magnet branch.

The estimated sustained load is **about 6.5 A at 12 V**. Allow 25.75 W for the Pi supply at its 5.15 V / 5 A output rating, 30.6 W for 102 pixels at 60 mA per pixel, and 5 W for other 5 V electronics. At an assumed 85% efficiency for each converter, those loads draw about 6 A from the 12 V supply. The remaining 0.5 A is an allowance for direct 12 V indicators. [52Pi power board specification](https://wiki.52pi.com/index.php?title=EP-0225) · [Adafruit pixel current estimate](https://learn.adafruit.com/adafruit-neopixel-uberguide/powering-neopixels/)

Before powering the bench, verify that the fuse holder, the fitted fuse’s DC rating and the shared feed wiring and terminals are suitable for this circuit. Match the terminals to the actual lead size. The listed 16–22 AWG spades do not fit the kit’s advertised 12 AWG leads. During bring-up, measure inrush and sustained current under the heaviest planned load and check them against the fuse’s time-current curve and temperature derating. Recheck the sizing before connecting the magnet, powered launcher or route servo. [Littelfuse fuse selection guide](https://lv.mouser.com/pdfDocs/Littelfuse_Fuseology_Selection_Guidepdf-4.pdf)

### Signals and loads

**Historical overview** · The board pad labels are from the former combined board. Use the [current stripboard pad labels](interface-board.md) when wiring the boards.

[![Illustrated wiring diagram with separate rows for break-beams, illuminated buttons, LCD, addressable LEDs, status lamps and yellow output lamps.](./media/test-bench-wiring-signals.webp)](./media/test-bench-wiring-signals.webp)

Open either diagram to zoom. Each row shows the route from the **ESP32-S3 breakout** through any interface or driver to the device. Repeated devices share an illustration, with individual channels called out. Power and return labels refer to the first diagram. For assembly, match terminal markings on the actual parts and use the [modular interface connections](interface-board.md). Use the [GPIO plan](#esp32-s3-gpio-assignments) to configure the matching hardware mapping.

## Wire-by-wire connections

Each line below names both ends of one conductor or factory-assembled cable. A distribution node is a named electrical junction. The physical splitter layout and spare terminal allocation still need checking on the carrier. USB, the adapter’s mains lead, the Pi cooler lead and internal strip copper remain factory assemblies.

### Supply and distribution

[![Point-to-point diagram for the adapter, Anderson inlet, main fuse, four-way block, Pi and 5 V distribution.](./media/test-bench-wires-supply.webp)](./media/test-bench-wires-supply.webp)

Verify that the converter returns share the required common DC reference. If the converter is isolated, establish the output-side ground bond at the intended distribution point. The 5 V lighting return runs back to the converter. Use terminals and splices rated for the conductors and current.

### Eight sensor pairs

[![Five device leads per break-beam pair, showing every emitter and receiver power and return wire, each signal, and conditional external pull-ups.](./media/test-bench-wires-sensors.webp)](./media/test-bench-wires-sensors.webp)

### Ten illuminated buttons

**Historical drawing** · For current switch connections, follow the [five-channel pull-up board](interface-board.md#pull-up-pull-down).

[![Individual switch inputs, interface-board pads, daisy-chained contact returns and separate ring supply and return leads for all ten buttons.](./media/test-bench-wires-buttons.webp)](./media/test-bench-wires-buttons.webp)

### Display and addressable pixels

**Historical drawing** · The image shows the combined board and the earlier two-feed LED layout. Use the [RGB strip interface](interface-board.md#rgb-strip-interface) and [LCD interface](interface-board.md#lcd-interface) for assembly.

[![Every external wire for display and interface-board power, both I²C sides, both perimeter power feeds and the two console strip links.](./media/test-bench-wires-lcd-pixels.webp)](./media/test-bench-wires-lcd-pixels.webp)

### Ten fixed-colour status lamps

[![Separate 5 V lead and PCA9685 signal terminal for each status lamp, plus the four controller leads.](./media/test-bench-wires-indicators.webp)](./media/test-bench-wires-indicators.webp)

LED0–LED9 are proposed channel assignments in physical lamp order. Match them to the final panel configuration. Confirm open-drain mode, lamp current and power-on behaviour on the fitted module. [PCA9685 datasheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)

### Switched lamps and planned actuators

[![F5305S terminal layout with each supply, trigger and output lead for both yellow lamps, and dashed proposed wires for the trap magnet and unselected actuators.](./media/test-bench-wires-switched.webp)](./media/test-bench-wires-switched.webp)

The selected JZK F5305S is an optocoupled MOSFET switch. The labelled product drawing identifies **DC+ / DC−** as the supply pair and **OUT+ / OUT−** as the load pair. Verify the trigger-side polarity, 3.3 V operation and power-up OFF state on the fitted module. [Labelled F5305S terminal reference](https://m.media-amazon.com/images/I/61LcQgEhVPL._AC_SL1111_.jpg)

A third F5305S is proposed for the trap. Its diagram shows both magnet leads and the intended suppression connection across the load. The branch remains open until the suppression device and orientation, measured load and duty, fuse, controller output and startup OFF behaviour are verified. The launcher has its own planned fused 12 V branch and pulse cutoff. The route servo has a reserved GPIO and pending supply selection. [Launcher wiring and fuse](interface-board.md#launcher-coil-driver-and-flyback-protection)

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
| Button | Normally-open contacts → ESP input and ground through the [pull-up board](interface-board.md#pull-up-pull-down). |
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

The 2 m roll leaves 19 spare pixels. The power budget allows **102 pixels**, or **6.12 A at 5 V** at 60 mA per pixel.

The perimeter strip runs inside the walls at **z≈110**, with its feed gap on the right near **y=285**. Pixels and factory joins sit clear of bends. The RGB board’s three-pin OUT takes power and data to the first pixel. Data chains from the perimeter to the two console rows. Check the voltage at the far end under load before deciding if the strip needs another power feed.

| Interface | Connection |
| --- | --- |
| **74AHCT125** buffer | ESP 3.3 V LED data → 5 V strip data, through **330 Ω**. One channel serves the chained strip. |
| **Bidirectional I²C level shifter** | ESP SDA/SCL at 3.3 V ↔ LCD SDA/SCL at 5 V. |

The [RGB strip interface](interface-board.md#rgb-strip-interface) lists the buffer connections. The [LCD interface](interface-board.md#lcd-interface) explains when to use the level shifter. LCD configuration must match the display's I²C address and driver.

### Panel status indicators

The ten fixed-colour [P25 indicators](shopping-list.md#additional-panel-status-indicators) use one [P26 controller](shopping-list.md#additional-panel-status-indicators), with six channels spare. The circuit uses **5 V lamps**, **3.3 V I²C logic** and open-drain outputs.

Lamp current must remain within the controller's output ratings; resistors or a separate driver stage are required where it exceeds those ratings. I²C pull-ups stay at **3.3 V**, with a common ground.
