# Modular controller

**Revision F2** pairs a removable ESP32-S3 controller with four types of CAN module. Core handles switches, lighting, motion sensing and power distribution. All coil drivers sit on separate Coil +2 modules.

**Routed prototype design.** All five boards have four copper layers. They have not been built or tested. The CAN logic feed and switched outputs are disabled in the assembly specification. The released firmware does not drive these modules. Do not order or power this revision.

Select any image to enlarge it. The branded views are AI-generated illustrations based on the F2 KiCad renders. The logos, finish and component details may differ from the design. Use the labelled layouts to check placement and front copper. Dimensions exclude plugs and cable clearance.

The original KiCad renders use simplified models for the controller daughterboard, CAN and strip headers, crystal and watchdog. Fuse holders appear empty.

## Core

**172 × 96 mm** · Eight individual switch inputs, two switched 12 V outputs and two 5 V RGB strip ports. The socketed [ESP32-S3-DevKitC-1 v1.1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) faces the right edge for USB access. The LSM6DSOX measures rotation and acceleration. A PCA9306 connects the local I²C bus to the 5 V LCD header.

<div class="doc-mockup-gallery controller-views controller-views--wide">
  <figure class="controller-product">
    <img src="./media/controller-f2-core-branded.webp" width="1536" height="1024" alt="Illustration of pinballCTL Core with the removable controller on the right and three banks of power terminals along the bottom." loading="lazy">
    <figcaption>Core · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-core-layout.svg" alt="Core with three supply inputs, eight switch plugs, two DC outputs, twelve distribution pairs, two RGB ports, LCD and two right-edge sockets labelled CAN A above CAN B." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-core.jpg" alt="Core with the socketed controller on the right and four two-screw outlets per voltage along the bottom." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

Core has two interchangeable sockets on one CAN bus. **CAN A** (J19) is above **CAN B** (J20) on the right edge. At one end of the chain, Core uses either socket. In the middle, each socket connects to a neighbouring module.

Three external supplies enter at the top. Each rail has one replaceable mini blade fuse holder near its input and **four positive and return pairs** along the bottom. That gives 12 outlets across the 24 V, 12 V and 5 V banks. Each bank shares its fuse across all four outlets. The two strip feeds have separate fuse holders. The DevKit takes power from USB, with its 5 V header pin disconnected.

## Input +8

**72 × 62 mm** · Eight dry-contact inputs in two rows of four. Each switch has a separate two-pin JST PH plug, a 4.7 kΩ pull-up to 3.3 V and a series resistor. Two ESD arrays cover the eight signal lines. The module uses logic power from the CAN cable. The two DC blocks pass a separate load feed straight through.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f2-input8-branded.webp" width="1351" height="1164" alt="Illustration of pinballCTL Input +8 with two rows of four white switch sockets." loading="lazy">
    <figcaption>Input +8 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-input8-layout.svg" alt="Eight switch sockets with individual pull-ups, two ESD arrays and four side connectors." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-input8.jpg" alt="Four white switch connectors along each of the top and bottom edges of Input +8." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

## Output +8

**82 × 96 mm** · Eight switched DC outputs in two banks of four. Each JST XH plug carries the board’s load supply and one MOSFET-switched return. The red LEDs indicate commands. They do not measure load current.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f2-output8-branded.webp" width="1159" height="1356" alt="Illustration of pinballCTL Output +8 with four output sockets at the top and four at the bottom." loading="lazy">
    <figcaption>Output +8 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-output8-layout.svg" alt="Output +8 with four low-side switches on each edge, four dual drivers and the central controller." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-output8.jpg" alt="Output +8 with eight MOSFET positions and a dedicated two-pin plug for each channel." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

Both banks share one supply voltage. A 5 V lamp group and a 12 V lamp group use separate modules with separate feeds. The CAN cable can continue between them.

## Coil +2

**78 × 88 mm** · Two pulse-only coil channels share a replaceable fuse holder. Both use the same external 12 V or 24 V feed. The through connection branches off before the local fuse. The two terminal blocks at the bottom each provide a positive supply and a switched return.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f2-coil2-branded.webp" width="1254" height="1254" alt="Illustration of pinballCTL Coil +2 with a fuse holder at the top and two green coil terminals below." loading="lazy">
    <figcaption>Coil +2 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-coil2-layout.svg" alt="Coil +2 with a shared fuse, pulse timer, two MOSFETs and two output blocks." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-coil2.jpg" alt="Coil +2 with the fuse holder above the controller and two green coil terminals at the bottom." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

The circuit includes a watchdog, a dual pulse timer, an output inhibit and [flyback diodes](https://www.st.com/resource/en/datasheet/stps5l60.pdf). The timing parts are marked do not populate. Coil energy, cutoff timing and temperature remain unverified. The fault LED is under logic control. The circuit lacks independent current sensing and a separate power disconnect. The board has no approved coil or continuous-hold rating.

## Light +2

**72 × 72 mm** · Two 5 V addressable strip ports. Each JST VH connector carries power, data and return. Each channel has a fuse holder, bulk capacitor footprint, 74AHCT125 buffer channel, 330 Ω series resistor and 10 kΩ input pull-down. Strip power comes from the separate 5 V load feed.

<div class="doc-mockup-gallery controller-views">
  <figure class="controller-product">
    <img src="./media/controller-f2-light2-branded.webp" width="1254" height="1254" alt="Illustration of pinballCTL Light +2 with two fuse holders and a pair of white strip connectors." loading="lazy">
    <figcaption>Light +2 · Branded illustration</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-light2-layout.svg" alt="Light +2 with two separately fused strip headers at the bottom and the data buffer beside them." loading="lazy">
    <figcaption>Labelled layout</figcaption>
  </figure>
  <figure>
    <img src="./media/controller-f2-light2.jpg" alt="Light +2 with two capacitor positions, two fuse holders and two white strip connectors." loading="lazy">
    <figcaption>KiCad 3D render</figcaption>
  </figure>
</div>

## Power and CAN

The expansion modules share the same connector layout. **DC in** sits above **CAN in** on the left. **DC through** sits above **CAN out** on the right. The outward-facing two-screw blocks pass the same voltage onward. A change of load voltage requires a new feed from Core.

![Core feeding two Coil +2 modules, one Output +8, one Input +8 and one Light +2. CAN A connects Core to the first module in the chain. CAN B is unused. Separate branches supply 24 V, 12 V and 5 V loads.](./media/controller-modular.svg)

Each module uses an [STM32G0B1](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) and a [TCAN3413](https://www.ti.com/lit/ds/symlink/tcan3413.pdf) transceiver. The four-pin Micro-Fit connectors carry ground (1), CAN low (2), CAN high (3) and 5 V logic power (4). The two ends of the chain each use a 120 Ω termination link.

## Validation status

All five projects passed KiCad’s electrical and layout checks with zero unrouted connections and no schematic-to-board mismatches. The internal layers carry ground and supply copper. Current capacity, fuse coordination, CAN communication, connector fit and thermal performance have no bench validation. See [Hardware compatibility](../../developer-guide/hardware-compatibility.md) for hardware supported by current releases.
