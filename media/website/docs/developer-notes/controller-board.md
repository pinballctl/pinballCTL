# Modular controller

The current Pinball CTL One proposal puts **six coil outputs and two addressable LED strip outputs** on the main board. Small expansion boards would sit near the devices they serve. A builder could start with the main board and add only the channels needed for a particular playfield.

This is a design study. No modular PCB has been routed or tested. See [Hardware Compatibility](../developer-guide/hardware-compatibility.md) for equipment supported by current releases.

![Proposed main controller with two chained coil boards, one input board and one lighting board. Blue shows the data and logic supply route. Orange and purple show separate load power branches.](./media/controller-modular.svg)

## Connecting individual switches

The earlier shrouded headers accepted a multiway harness. A harness could use just one pair of contacts, but unplugging it would disconnect every switch on that header. The new proposal gives each dry-contact switch its own keyed two-pin plug, marked **IN** and **GND**. Connect the switch contact and its common return as a pair. Unused sockets stay empty. Powered optical sensors need an appropriate supply and compatible signal interface.

| Board | Proposed capacity | Placement |
| --- | --- | --- |
| Main | Six coil channels, two RGB strips and initially eight direct switch inputs | Near the cabinet controls, with USB access to the Pi |
| Coil | Two additional coil channels per board | Near a pair of kickers or bumpers |
| Lighting | Two more independently controlled strips per board | Close to the first pixels |
| Input | Fourteen independent switch plugs per board | Near a bank of targets or a group of lanes |

The eight main inputs and the sizes of the input and lighting boards are starting points. The example above provides ten coil channels, four strips and 22 switch inputs. A dual-wound flipper uses two channels. Keep flipper buttons and their time-critical actions local to the main controller for initial testing.

## What belongs on the boards

The [test-bench interfaces](test-bench/interface-board.md) provide the starting circuits. Integrating them removes separate stripboards and keeps the protection close to each device.

- **Inputs and lamp triggers.** Provide 4.7 kΩ pull-ups to 3.3 V for dry switches. Retain two active-high lamp trigger signals with 10 kΩ pull-downs for compatible external drivers. These signals cannot power lamps directly.
- **RGB strips.** Give each strip a 74AHCT125 buffer channel, a 330 Ω series resistor, a 10 kΩ input pull-down and local decoupling and bulk capacitance. Provide a separate fused 5 V feed and locking power, data and return connectors. Check the actual PCB connectors and traces against the load. The bench estimate of 6.12 A for 102 pixels illustrates why strip current needs its own supply path.
- **LCD.** Keep a local 3.3 V I²C connection and provide bidirectional level shifting for a 5 V LCD backpack. Keep 5 V pull-ups off the ESP bus.
- **Coils.** Use three independently fused pairs on the main board and one locally fused pair per coil module. Retain replaceable fuse holders, output pull-downs, fault indicators and hardware inhibition. Allow for suppression at each coil and an independent cutoff on pulse-only channels. The [launcher cutoff](test-bench/interface-board.md#launcher-pulse-protection) is specific to the trial solenoid. Hold-capable flipper outputs need separate validation.

## Passing data and power along the playfield

The proposal uses matching IN and OUT connectors to carry a differential CAN link and separately protected logic power from the main board through each module. A module would have a stable address, a local controller and a transceiver. The bus would terminate at the two physical ends. Keep I²C local to each board. See [Espressif TWAI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/twai.html) and [TI CAN bus termination guidance](https://www.ti.com/lit/ds/symlink/tcan334.pdf).

Load power would pass through dedicated keyed connectors. A coil module takes a fused local branch and passes the same supply and return onward. A blown local fuse should leave the data link and downstream feed available. Protect the incoming cable separately. Use separate 12 V and 24 V branches with one voltage per pair. The 5 V strip feed stays separate from both coil power and logic power. Never parallel separate supply outputs.

The first connector and cable carry the combined downstream current. Determine branch limits from simultaneous loads, inrush, voltage drop, fault current and temperature. Start a separately protected feed when necessary, keeping the data chain intact. No fuse rating, cable length or maximum module count is approved yet.

## Firmware and failure behaviour

Keep the existing Pi USB bridge and ESP32-S3 firmware project. The six local drivers should use eligible direct GPIOs. Reserve two native strip signals and verify the full pin allocation against the chosen module before layout. The existing button driver supports one local MCP23017 at address 0x20 with 14 usable inputs. A remote input board could reuse that arrangement on its own local bus.

Released firmware cannot discover or control these remote boards. Expansion requires drivers, address mapping and module firmware. The main ESP must enforce [coil safety](../technical-notes/esp32-s3-firmware.md#coil-safety) for every request. Each remote driver must also fail off independently on reset, lost permission, stale traffic or timeout. Restoration must require fresh valid state and a new request. A reconnect must never replay a pulse. Keep channel locks distinct from routine cooldown and global inhibition. Voltage, current, temperature and fuse continuity require sensors. No dashboard change is planned in this phase.

## Evidence and next tests

Revision C grouped 16 outputs in four banks on one PCB. Its standalone sketch passed simulated checks for 64 matrix positions, eight direct inputs and 16 lamps. KiCad reported no layout violations or unconnected pads with its packaged footprints. The later compact concept retained all 16 outputs. Distributed boards reduce unused hardware and let short local switch leads replace long individual cable runs. Earlier layout and simulation checks do not validate this proposal.

Start with six inhibited outputs and two strip channels on the main board. Test one two-channel module, then two in series with dummy loads. Measure end-to-end latency, peak current, voltage drop and temperature. Test duplicate addresses, bus interruption, brownouts, a stalled module and a disconnected downstream cable. Verify each local cutoff and independent power interruption before any live coil test. A fuse alone may leave a stuck coil drawing normal current.
