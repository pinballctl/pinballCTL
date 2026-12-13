# Modular controller

The current Pinball CTL One proposal puts **six coil outputs, two lamp drivers and two addressable LED strip outputs** on the main board. Small expansion boards would sit near the devices they serve. A builder could start with the main board and add only the channels needed for a particular playfield.

This is a design study. No modular PCB has been routed or tested. See [Hardware Compatibility](../../developer-guide/hardware-compatibility.md) for equipment supported by current releases.

![Proposed main controller with two chained coil boards, one input board, one RGB strip board and one Output +8 board with two banks of four switched DC outputs. Blue shows the data and logic supply route. Orange and purple show separate load power branches.](./media/controller-modular.svg)

## Connecting individual switches

The earlier shrouded headers accepted a multiway harness. A harness could use just one pair of contacts, but unplugging it would disconnect every switch on that header. The new proposal gives each dry-contact switch its own keyed two-pin plug, marked **IN** and **GND**. Connect the switch contact and its common return as a pair. Unused sockets stay empty. Powered optical sensors need an appropriate supply and compatible signal interface.

| Board | Proposed capacity | Placement |
| --- | --- | --- |
| Main | Six coil channels, two switched lamps, two RGB strips, an onboard gyroscope and accelerometer, and initially eight direct switch inputs | Rigidly mounted to the cabinet, with USB access to the Pi |
| Coil | Two additional coil channels per board | Near a pair of kickers or bumpers |
| Output +8 | Eight independently switched DC loads at one supply voltage | Near a group of lamps or indicators |
| RGB lighting | Two more independently controlled strips per board | Close to the first pixels |
| Input +8 | Eight individual switch plugs in two rows of four | Near a bank of targets or a group of lanes |

The main board has eight direct switch inputs. Each **Input +8** adds eight more. The smaller layout replaces the proposed 14-plug board so a module can fit close to a group of switches. To add another group, connect CAN OUT to the next module’s CAN IN using the same four-pin cable for data and logic power. Give each module a unique address.

The example above has 16 switch inputs, ten coil channels, two onboard lamp outputs, eight switched DC outputs and four strips. A second Input +8 would bring the total to 24 switch inputs. A dual-wound flipper uses two channels. Keep flipper buttons and their time-critical actions local to the main controller for initial testing.

## What belongs on the boards

The [test-bench interfaces](interface-board.md) provide the starting circuits. Integrating them removes separate stripboards and keeps the protection close to each device.

- **Switch inputs.** Provide 4.7 kΩ pull-ups to 3.3 V for dry switches on both the main and input boards.
- **Switched lamps.** Integrate two MOSFET drivers on the main board so the [two bench indicator lamps](inventory.md) can connect without separate driver modules. Give each lamp its own two-pin output. Use a 10 kΩ pull-down on each active-high driver input and a separately fused DC lamp supply matched to the lamps. Verify that every channel stays off during startup, reset and communication loss.
- **RGB strips.** Give each strip a 74AHCT125 buffer channel, a 330 Ω series resistor, a 10 kΩ input pull-down and local decoupling and bulk capacitance. Provide a separate fused 5 V feed and locking power, data and return connectors. Check the actual PCB connectors and traces against the load. The bench estimate of 6.12 A for 102 pixels illustrates why strip current needs its own supply path.
- **LCD.** Keep a local 3.3 V I²C connection and provide bidirectional level shifting for a 5 V LCD backpack. Keep 5 V pull-ups off the ESP bus.
- **Coils.** Use three independently fused pairs on the main board and one locally fused pair per coil module. Retain replaceable fuse holders, output pull-downs, fault indicators and hardware inhibition. Allow for suppression at each coil and an independent cutoff on pulse-only channels. The [launcher cutoff](interface-board.md#launcher-pulse-protection) is specific to the trial solenoid. Hold-capable flipper outputs need separate validation.

## Output +8

Output +8 expands the original lamp board proposal to cover compatible DC loads that only need on/off control. Each of the eight two-pin outputs has its own MOSFET switch and status LED. The two rows of four keep the board compact. Bank A (1–4) and Bank B (5–8) share **one load voltage per board**.

The separate fused two-pin feed from the main board sets the voltage for all eight outputs. The MOSFETs switch that supply without converting it. To mix voltages, give each Output +8 its own CAN address and connect its load feed to the appropriate rail. For example, these modules could share a single CAN chain.

| Module | Load feed | Example loads |
| --- | --- | --- |
| First | 12 V | 12 V panel lamps |
| Second | 5 V | 5 V LED indicators with built-in current limiting |
| Third | 24 V | 24 V DC stack light segments |

Only the four-pin CAN and logic cable links these boards. Even 5 V loads need their own power branch and return. Mark each board and load cable with its supply voltage. Changing the feed changes the voltage on **every** channel.

The three voltages are design targets. Verify component ratings, startup current, voltage drop and temperature at each voltage before setting limits per channel and per board. Test that all channels stay off through startup, reset and communication loss. Keep solenoids on the dedicated coil drivers and addressable strips on the RGB outputs. Motors, relay coils and other inductive loads need separate protection and validation.

## Onboard motion sensing

Fit one six-axis motion sensor directly on the main board. The three-axis gyroscope measures how quickly the cabinet rotates. The accelerometer measures nudges and provides a gravity reference for checking the cabinet angle when stationary. Keeping both in one package saves space and leaves the switch inputs free.

The [ST LSM6DSOX](https://www.st.com/resource/en/datasheet/dm00557899.pdf) is a candidate for the local 3.3 V I²C bus. Mark the sensor axes on the PCB and calibrate with the board fixed in its installed position. The existing [bench accelerometer](inventory.md) uses the MMA8452 driver. The combined sensor needs its own driver in the same firmware project.

Before enabling tilt events, compare deliberate nudges with flipper strikes, bumper hits and simultaneous coil pulses. Check the resting angle after warm-up and verify that normal play does not trigger false tilt events.

## Main board power rails

Group four labelled distribution rails on the main board. The proposed design takes regulated DC from external supplies. It does not generate the lower voltages from the 24 V input.

| Rail | Intended use |
| --- | --- |
| +24 V | Fused branches for 24 V coils and compatible DC loads |
| +12 V | Fused branches for 12 V coils and compatible DC loads |
| +5 V | Logic, 5 V loads, addressable strips and compatible peripherals on separately protected branches |
| GND | Common DC reference with dedicated return terminals for each load branch |

Keep the three positive rails separate. Each coil pair takes one supply voltage. Route load returns back to the distribution point so coil and strip current stays out of the USB and signal wiring. Keep external 5 V isolated from USB VBUS to prevent backfeeding. Confirm that the selected supplies allow a common return and check the ground rail for the combined load before assigning ratings.

## Passing data and power along the playfield

The proposed four-pin IN and OUT connectors carry CAN H, CAN L, ground and a separately protected 5 V logic supply. An Input +8 needs only this cable. Dedicated load feeds keep load current out of the expansion cable and avoid fitting a load voltage converter to every module. A single eight-pin cable carrying all three rails would require intermediate boards to handle downstream load currents.

Each module would have a stable address, a local controller and a transceiver. The bus would terminate at the two physical ends. Keep I²C local to each board. See [Espressif TWAI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/twai.html) and [TI CAN bus termination guidance](https://www.ti.com/lit/ds/symlink/tcan334.pdf).

Load power would pass through dedicated keyed connectors. A coil module takes a fused local branch and passes the same supply and return onward. A blown local fuse should leave the data link and downstream feed available. Protect the incoming cable separately. Use separate 12 V and 24 V branches with one voltage per pair. The 5 V strip feed stays separate from both coil power and logic power. Never parallel separate supply outputs.

The first connector and cable carry the combined downstream current. Determine branch limits from simultaneous loads, inrush, voltage drop, fault current and temperature. Start a separately protected feed when necessary, keeping the data chain intact. No fuse rating, cable length or maximum module count is approved yet.

## Firmware and failure behaviour

Keep the existing Pi USB bridge and ESP32-S3 firmware project. The six local drivers should use eligible direct GPIOs. Reserve two native strip signals and verify the full pin allocation against the chosen module before layout. The existing button driver supports one local MCP23017 at address 0x20 with 14 usable inputs. An Input +8 could reuse that driver on its own local bus and expose only eight channels. Test two chained modules with the same switch number active on both to verify that their events remain distinct.

Released firmware cannot discover or control these remote boards. Expansion requires drivers, address mapping and module firmware. The main ESP must enforce [coil safety](../../technical-notes/esp32-s3-firmware.md#coil-safety) for every request. Each remote driver must also fail off independently on reset, lost permission, stale traffic or timeout. Restoration must require fresh valid state and a new request. A reconnect must never replay a pulse. Keep channel locks distinct from routine cooldown and global inhibition. Voltage, current, temperature and fuse continuity require sensors. No dashboard change is planned in this phase.

## Evidence and next tests

Revision C grouped 16 outputs in four banks on one PCB. Its standalone sketch passed simulated checks for 64 matrix positions, eight direct inputs and 16 lamps. KiCad reported no layout violations or unconnected pads with its packaged footprints. The later compact concept retained all 16 outputs. Distributed boards reduce unused hardware and let short local switch leads replace long individual cable runs. Earlier layout and simulation checks do not validate this proposal.

Start with six inhibited outputs and two strip channels on the main board. Test one two-channel module, then two in series with dummy loads. Measure end-to-end latency, peak current, voltage drop and temperature. Test duplicate addresses, bus interruption, brownouts, a stalled module and a disconnected downstream cable. Verify each local cutoff and independent power interruption before any live coil test. A fuse alone may leave a stuck coil drawing normal current.
