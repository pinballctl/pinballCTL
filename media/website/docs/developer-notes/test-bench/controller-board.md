# Modular controller

**Revision F3** uses one CAN bus with four separately protected 5 V logic feeds. The design target is 32 expansion modules in four groups of eight. Each Coil +2 module has two actuator channels with separate pulse and hold outputs.

**Engineering prototype only.** The six boards have passed CAD checks. The logic feeds and switched outputs are disabled in the assembly specification. The current firmware cannot operate the CAN modules. Do not order, assemble or power this revision.

Select any image to enlarge it. Each gallery opens with a branded AI illustration based on the F3 layout. Component details, markings and finishes may differ. Use the annotated KiCad view, labelled layout and original 3D render for placement. Refer to the engineering files for wiring. The DevKit, CAN and strip headers, crystal and watchdog use simplified models. Fuse holders are empty. Dimensions exclude plugs and cable clearance.

## Core

**172 × 106 mm** · Eight individual switch inputs, two switched 12 V outputs and two 5 V RGB strip ports. The removable [ESP32-S3-DevKitC-1 v1.1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) faces the right edge for USB access. The LSM6DSOX measures rotation and acceleration. A PCA9306 connects the local I²C bus to the 5 V LCD header.

<div class="doc-mockup-gallery controller-views controller-views--wide">
  <figure class="controller-product">
    <img src="./media/controller-f3-core-branded.webp" width="1536" height="1024" alt="Branded illustration of the pinballCTL Core F3 board in green with white lettering and the mint pinball logo." loading="lazy">
    <figcaption>Core · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-core-guide.svg" width="2120" height="1370" alt="Core with CAN A and CAN B, three rail inputs and four pairs per voltage along the bottom." loading="lazy">
    <figcaption>Annotated KiCad view</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-core-layout.svg" alt="Core layout showing the DevKit sockets, three section fuses and outlets J12 to J15." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-core.jpg" alt="Core with the removable controller and outward-facing DC terminals." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

Three supplies enter at the top. Each of the 24 V, 12 V and 5 V banks has a replaceable mini blade fuse holder and four pairs of outward-facing terminals. The two RGB strip feeds have their own fuse holders. The DevKit takes power from USB with its 5 V header pin disconnected.

**CAN A** (J19) is above **CAN B** (J20) on the right edge. Both sockets share one bus and one logic feed. Either socket can start a chain. With Core in the middle, the two sides share the first group’s power budget.

## Power and CAN

The four-pin Micro-Fit cable carries ground (1), CAN low (2), CAN high (3) and logic 5 V (4). Each active module has an [STM32G0B1](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) and a [TCAN3413](https://www.ti.com/lit/ds/symlink/tcan3413.pdf) transceiver. The **END** link selects 120 Ω termination at each physical end of the bus. **SWD** is the module programming and debug header.

![Core starts a single chain at CAN A. CAN B is unused. Three separate pairs from Core supply Section 5 adapters between groups of eight modules. Only Core and the last module have termination in this example.](./media/controller-modular.svg)

| 5 V connection on Core | Purpose | Protection after the bank fuse F3 |
| --- | --- | --- |
| CAN A and CAN B | Group 1, up to eight modules in the design calculation | Core electronic fuse U1 |
| J12 | General 5 V outlet | Shared bank protection only |
| J13 | Group 2 through a Section 5 adapter | F6 and the adapter’s electronic fuse |
| J14 | Group 3 through a Section 5 adapter | F7 and the adapter’s electronic fuse |
| J15 | Group 4 through a Section 5 adapter | F8 and the adapter’s electronic fuse |

At an assumed 100 mA per module plus 50 mA on Core, the first logic feed carries 0.85 A and each additional feed carries 0.80 A. Dividing the chain keeps the full 3.25 A off any one CAN cable. A separate allowance of 2.50 A for 40 pixels, display and buffers brings the 5 V estimate to **5.75 A** before adapter overhead, wiring losses and startup. The 7.5 A supply used for review is an assumption. Cable drop, simultaneous startup, bus length and message timing still need testing.

**Load power stays separate.** On active modules, DC in sits above CAN in on the left and DC through sits above CAN out on the right. The DC blocks pass the same voltage onward. A change of load voltage needs a new branch from Core. The through path carries the downstream load as well as any local demand at the input.

## Section 5

**60 × 55 mm** · This inline adapter starts another 5 V section without adding a CAN address or termination. Ground and both data lines continue through the adapter. Incoming pin 4 ends at the connector. A separate 5 V and return pair from Core feeds the [TPS26601 electronic fuse](https://www.ti.com/lit/ds/symlink/tps2660.pdf), which supplies outgoing pin 4.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f3-section5-branded.webp" width="1254" height="1254" alt="Branded illustration of the pinballCTL Section 5 F3 board in green with white lettering and the mint pinball logo." loading="lazy">
    <figcaption>Section 5 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-section5-guide.svg" width="1760" height="1560" alt="Section 5 with the incoming pin 4 left open and outgoing pin 4 fed from the separate 5 V input." loading="lazy">
    <figcaption>Annotated KiCad view</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-section5-layout.svg" alt="Section 5 layout showing the eFuse, open power link and two CAN sockets." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-section5.jpg" alt="Section 5 with a 5 V pair above the left CAN socket." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

The adapter has no load-power through connector. Its 5 V input link is omitted. The shared ground means the groups have no galvanic isolation.

## Input +8

**72 × 62 mm** · Eight dry-contact inputs in two rows of four. Each switch has a separate two-pin JST PH plug, a 4.7 kΩ pull-up to 3.3 V and a series resistor. Two ESD arrays cover the eight signals. Logic power comes from CAN pin 4. The two DC blocks pass a separate pair straight through, with neither conductor connected to the input electronics.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f3-input8-branded.webp" width="1351" height="1164" alt="Branded illustration of the pinballCTL Input +8 F3 board in green with white lettering and the mint pinball logo." loading="lazy">
    <figcaption>Input +8 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-input8-guide.svg" width="1760" height="1560" alt="Input +8 with eight switch plugs and the independent DC through path." loading="lazy">
    <figcaption>Annotated KiCad view</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-input8-layout.svg" alt="Input +8 layout showing two banks of input filters and ESD protection." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-input8.jpg" alt="Input +8 with four white plugs at each end and two side-mounted DC blocks." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

## Output +8

**82 × 96 mm** · Eight switched DC outputs in two banks of four. Each JST XH plug carries the board’s load supply and one MOSFET-switched return. The red LEDs show commands. Both banks share one supply voltage, so 5 V and 12 V lamps need separate modules and separate feeds. The CAN cable continues between them.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f3-output8-branded.webp" width="1254" height="1254" alt="Branded illustration of the pinballCTL Output +8 F3 board in green with white lettering and the mint pinball logo." loading="lazy">
    <figcaption>Output +8 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-output8-guide.svg" width="1760" height="1560" alt="Output +8 with two rows of four switched outputs." loading="lazy">
    <figcaption>Annotated KiCad view</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-output8-layout.svg" alt="Output +8 layout showing eight MOSFETs, gate drivers and connector banks." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-output8.jpg" alt="Output +8 with eight two-pin connectors and four-pin CAN sockets." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

## Coil +2

**112 × 114 mm** · Two independently commanded mechanisms share one fused **12 V or 24 V** load supply. Each three-way terminal, J6 or J8, has a switched positive (+), a pulse return (P) and a hold return (H). Both windings must suit the same supply. The board has no second hold-voltage rail. Never join 12 V and 24 V.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f3-coil2-branded.webp" width="1254" height="1254" alt="Branded illustration of the pinballCTL Coil +2 F3 board in green with white lettering and the mint pinball logo." loading="lazy">
    <figcaption>Coil +2 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-coil2-guide.svg" width="1760" height="1560" alt="Coil +2 with two pulse and hold selectors, a fuse holder, current monitors and two three-way coil terminals." loading="lazy">
    <figcaption>Annotated KiCad view</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-coil2-layout.svg" alt="Coil +2 layout showing the independent timing windows, sensing and output stages." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-coil2.jpg" alt="Coil +2 with the four winding drivers, two green coil blocks and two white enable headers." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

| Mechanism | Intended control |
| --- | --- |
| Pulse-only solenoid | A short, time-limited pulse on P. The hold selector stays open. |
| Dual-winding flipper | P drives the power winding. After the pulse window, H can drive the separate hold winding. |
| Single winding rated for reduced-current hold | P delivers the initial pulse followed by current-limited PWM on the same winding. H stays unused. |
| Mechanism with its own hold electronics | J7 or J9 provides an optional active-low enable for compatible external electronics. It cannot supply winding current. The interface and any end-of-stroke switch require a mechanism-specific review. |

JP2 and JP3 select the hold path for each assembly. Two [hardware timers](https://www.ti.com/lit/ds/symlink/cd74hc221.pdf) limit the initial pulse and the total on-time. Each channel has a shunt, [current sensor](https://www.ti.com/lit/ds/symlink/ina240.pdf), comparators, high-side disconnect and two low-side drivers with [flyback diodes](https://www.st.com/resource/en/datasheet/stps5l60.pdf). A peak-current trip on either channel inhibits both. The fault LED is under logic control.

**Hold is disabled.** Timing components, current thresholds, output permission and external enable links are omitted. The controller still needs local firmware to enforce current, release, cooldown and communication timeouts. No coil, hold duty cycle or continuous-on time has been approved.

## Light +2

**72 × 72 mm** · Two 5 V addressable strip ports. Each JST VH connector carries power, data and return. Each channel has a fuse holder, bulk capacitor footprint, 74AHCT125 buffer channel, 330 Ω series resistor and 10 kΩ input pull-down. Strip power comes from the separate 5 V load feed.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f3-light2-branded.webp" width="1254" height="1254" alt="Branded illustration of the pinballCTL Light +2 F3 board in green with white lettering and the mint pinball logo." loading="lazy">
    <figcaption>Light +2 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-light2-guide.svg" width="1760" height="1560" alt="Light +2 with two fused strip ports and the 5 V data buffer." loading="lazy">
    <figcaption>Annotated KiCad view</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-light2-layout.svg" alt="Light +2 layout showing the strip feeds, data lines and buffer." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f3-light2.jpg" alt="Light +2 with two bulk capacitors and two white strip plugs." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

## Validation status

All six four-layer projects passed KiCad electrical and layout checks with zero open connections and no schematic-to-board mismatches. The assembly review covered 503 fitted positions and 35 omitted components across one of each board. These are design-file checks. Connector fit, fuse coordination, fault response, temperatures and the 32-module chain remain unverified. See [Hardware compatibility](../../developer-guide/hardware-compatibility.md) for hardware supported by current releases.
