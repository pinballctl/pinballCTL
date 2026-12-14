# F2 modular controller boards

**Routed engineering prototypes. Hold fabrication, assembly and power-up.** The projects are electrically connected in CAD. They have no physical sign-off, load approval or working CAN firmware. Each review package intentionally omits the switched-output permission links and the Core logic-feed enable link. No fuse should be fitted on this evidence.

| Board | KiCad project | Outline | PCB area saved from F1 | Assembly positions |
| --- | --- | ---: | ---: | ---: |
| Core | [controller](controller/Core.kicad_pro) | 172 × 96 mm | 17.5% | 116 |
| Input +8 | [switches](switches/Input8.kicad_pro) | 72 × 62 mm | 22.2% | 57 |
| Output +8 | [outputs](outputs/Output8.kicad_pro) | 82 × 96 mm | 25.7% | 112 |
| Coil +2 | [coils](coils/Coil2.kicad_pro) | 78 × 88 mm | 25.4% | 70 |
| Light +2 | [lighting](lighting/Light2.kicad_pro) | 72 × 72 mm | 37.0% | 43 |

One of each uses 40,896 mm² of bare board area, down from 53,792 mm². The [connection overview](Overview.svg) instead shows two Coil +2 modules. The 12 distribution outlets set a practical width limit on Core. Its bank holders sit near the supply inputs to shorten the unfused paths. The smaller modules retain four M3 mounting holes and side access to the separate load and CAN connections. Plugs, cable bends and service clearances are outside these dimensions.

## Reviewing a board

Use KiCad 10 with the standard libraries. Keep the project, schematic, PCB, local library table, F2 symbols and WRL files together. Each local library is specific to its own project. The symbols use named nets and simplified pin types, including passive pins. Electrical rule checks cannot establish a correct pinout, safe startup or component suitability.

- **Layout.svg** shows component extents and front-layer routing. The S marking means switched return. **Render.jpg** comes from KiCad. The removable DevKit, Micro-Fit and VH headers, crystal and watchdog use simplified 3D envelopes where applicable. The renders show provisional parts and empty fuse holders. Check mating geometry against real parts.
- **Components.csv** lists footprint centres in millimetres, measured right and down from the top left. **Connections.csv** maps provisional IC and connector pins. NC denotes an unused pin. Both files are for review only.
- **BOM-review.csv** groups components, separates fitted and omitted quantities, and records candidate parts or specifications. Passive part numbers, tolerance, voltage derating, LED brightness, pin lengths and procurement availability require review. The removable ESP32-S3-DevKitC-1 v1.1, mating plugs, wires, jumper caps, fuses, supplies and mounting hardware are separate.
- Each **REVIEW-ONLY.zip** contains four copper plots, board outline, masks, silkscreens, front paste, plated and non-plated drill files, Gerber job, KiCad positions and a matching review BOM. The KiCad position origin differs from the component-centre table. Check component rotation, polarity and paste apertures with the assembler. DNP parts are left out of the positions. Confirm stencil treatment separately. Do not send these packages for production.

## Routing and checks

Four layers use front and back routing, an internal ground plane and an internal load layer. Input +8 keeps the passed-through pair separate from logic ground. Core splits the load layer by voltage. Coil +2 has a separate fused region and an upstream through path. The other load boards share a common return with logic. Review diverted load current through CAN and USB grounds during a broken return before any powered test.

KiCad 10.0.9 reported zero schematic violations, layout violations, unconnected items or schematic parity mismatches on each project after refilling the zones. The review rules use 0.20 mm minimum trace width, 0.15 mm copper clearance and 0.20 mm minimum drilled hole. The watchdog footprint includes small thermal holes. The assembler must check its via treatment. The four-layer process, trace dimensions, current paths and controlled impedance have no supplier approval.

Across the five projects, 1,382 distinct numbered pin assignments matched the schematic netlists. The assembly exports contain 398 fitted positions. The other 44 positions are 20 mounting holes and 24 intentionally omitted parts. These totals cover one board of each type. The results only check consistency with the design files.

## Interfaces and release conditions

[Prototype loads and verification](Power-review.md) records the assumed loads, candidate fuses, protection gaps and bench acceptance criteria. No assumed current or pulse value is an operating rating.

Core uses a [socketed DevKit](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html). Its 5 V header contact is open. Its 3.3 V rail powers the onboard logic from USB. Check backfeed through signal pins with either supply absent, antenna clearance, socket pitch and USB accessibility before releasing the PCB. The inter-board logic feed comes from the separate 5 V input.

The four-pin Micro-Fit contact order is ground, CAN low, CAN high and logic 5 V. Use one linear bus with termination only at the two ends. The [STM32G0B1](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) node design assigns PD0 and PD1 to CAN receive and transmit. Its [8 MHz crystal](https://abracon.com/parametric/crystals/ABMM-8.000MHZ-B2-T) has an 18 pF load specification. The two 27 pF capacitors assume approximately 4.5 pF of stray capacitance. Verify oscillator startup and timing.

The current ESP32-S3 firmware lacks the CAN module transport, addressing, node watchdog protocol and LSM6DSOX driver. The existing motion driver targets MMA8452. The new PCB pins are not an active firmware manifest. No firmware or dashboard changes are included. Before any actuator use, preserve the ESP’s existing arming, PIN Safe, heartbeat, cooldown and latched fault checks. Nodes also need a local safe state on timeout, duplicate addresses, stale or replayed frames, reset and bus failure. A restored connection must never replay an old pulse.
