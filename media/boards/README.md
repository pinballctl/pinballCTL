# F3 modular controller boards

**Engineering review only. Hold fabrication, assembly and power-up.** The six four-layer KiCad projects have routed copper and matching schematics. There is no release for powered operation. The electronics, cable assemblies, fuses and component choices need independent review. No CAN module firmware is available.

| Board | Project | Outline | Fitted positions in review BOM | Omitted |
| --- | --- | ---: | ---: | ---: |
| Core | [controller](controller/Core.kicad_pro) | 172 × 106 mm | 119 | 10 |
| Section 5 | [section](section/Section5.kicad_pro) | 60 × 55 mm | 18 | 1 |
| Input +8 | [switches](switches/Input8.kicad_pro) | 72 × 62 mm | 57 | 8 |
| Output +8 | [outputs](outputs/Output8.kicad_pro) | 82 × 96 mm | 112 | 1 |
| Coil +2 | [coils](coils/Coil2.kicad_pro) | 112 × 114 mm | 154 | 15 |
| Light +2 | [lighting](lighting/Light2.kicad_pro) | 72 × 72 mm | 43 | 0 |

The [connection overview](Overview.svg) shows a single end-fed bus. The four groups of eight are a design case. The three Section 5 adapters have no CAN addresses. The [power and protection review](Power-review.md) gives the assumptions and release blockers. See the [coil control review](coils/Control.md) for signal paths and required failure tests. All dimensions exclude plug clearance, cable bends and service space.

## Reviewing a board

Keep each KiCad 10 project, schematic, PCB, symbol table, local F3 library and referenced WRL files together. Use the standard KiCad footprint and 3D libraries. The symbols use named nets and simplified pin types, including passive pins. The checks cannot prove a manufacturer pinout, package fit, correct start-up or safe operation.

- **Branded.webp** is an AI illustration based on the layout. Component details, finish, markings and tracks may differ. Use the design files for engineering review.
- **Guide.svg** is a labelled top render with an embedded WebP image for viewing in a browser. **Render.jpg** is the perspective view from KiCad. The DevKit, CAN and VH headers, crystal and watchdog use simplified 3D envelopes. The fuse holders are empty. **Layout.svg** shows component extents and front-layer tracks. S denotes a switched return. On Coil +2, P and H denote the pulse and hold returns.
- **Components.csv** lists footprint centres in millimetres, measured right and down from the top left. **Connections.csv** maps IC, header, fuse holder and connector contacts. NC means unused. Use the schematic and board as the authoritative connectivity record.
- **BOM-review.csv** groups candidates and separates fitted and omitted quantities. Confirm order codes, passive choices, tolerances, voltage and thermal derating, lead lengths and availability. The DevKit, fuses, shunts for selector headers, mating plugs, wires, supplies and mounting hardware are separate.
- Each **REVIEW-ONLY.zip** contains the four copper layers, outline, masks, silkscreens, front paste, plated and non-plated drills, Gerber job, KiCad positions and matching review BOM. Positions use footprint origins and Y-up coordinates. DNP parts are omitted from positions. Paste artwork may still include their pads. Rotation, stencil and assembly setup remain open. Do not submit these packages for manufacture.

## Routing and checks

Front and back copper carry signals and local power. In1 is ground. In2 carries the split rails on Core, separate through conductors on Input +8, the load and fused regions on Coil +2, and the eFuse reference on Section 5. On the four active module types, a 1.2 mm back-layer trace connects both logic power contacts. Input +8 isolates its separate DC pair from the logic circuitry. The other load modules share ground. Check fault current through CAN and USB during a broken return. There is no galvanic isolation between CAN groups.

KiCad 10.0.9 reported zero electrical violations, layout violations, open connections or schematic parity mismatches after zone refill. Each project uses a minimum 0.20 mm track, 0.15 mm clearance and 0.20 mm drill. Verify mask, thermal via treatment, stack-up, current paths, loop areas, CAN pair geometry and the antenna region with the manufacturer. An automatic routing check cannot qualify current capacity or signal integrity.

All 1,749 numbered contact assignments matched the exported schematic netlists. The six position exports contain 503 fitted parts. The other 59 locations comprise 24 mounting holes and 35 DNP parts. The counts cover one of each project. No power, firmware or endurance result is implied.

## Interfaces and release conditions

Core uses a [socketed DevKit](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html). Its 5 V header contact is open. Its 3.3 V rail powers the onboard logic from USB. Check backfeed through signal pins with either supply absent, antenna clearance, socket pitch and USB accessibility before releasing the PCB. The inter-board logic feed comes from the separate 5 V input.

Core has two interchangeable sockets on one CAN bus. **CAN A** (J19) is above **CAN B** (J20) on the right edge. At one end of the chain, Core uses either socket. In the middle, each socket connects to a neighbouring module. The expansion modules retain their CAN IN and CAN OUT labels.

The four-pin Micro-Fit contact order is ground, CAN low, CAN high and logic 5 V. Use one linear bus with termination only at the two ends. The [STM32G0B1](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) node design assigns PD0 and PD1 to CAN receive and transmit. Its [8 MHz crystal](https://abracon.com/parametric/crystals/ABMM-8.000MHZ-B2-T) has an 18 pF load specification. The two 27 pF capacitors assume approximately 4.5 pF of stray capacitance. Verify oscillator startup and timing.

The current ESP32-S3 firmware lacks the CAN module transport, addressing, node watchdog protocol and LSM6DSOX driver. The existing motion driver targets MMA8452. The new PCB pins are not an active firmware manifest. No firmware or dashboard changes are included. Before any actuator use, preserve the ESP’s existing arming, PIN Safe, heartbeat, cooldown and latched fault checks. Nodes also need a local safe state on timeout, duplicate addresses, stale or replayed frames, reset and bus failure. A restored connection must never replay an old pulse.
