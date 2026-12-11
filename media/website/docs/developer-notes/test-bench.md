# Overview

The test bench provides physical inputs and visible outputs for testing Ball Management, Scoring and event handling. The current Prototype 4 layout pairs a removable MDF playfield with an electronics bay in a wooden enclosure. The console layout includes an LCD, input buttons and yellow flipper output indicators. See [Wiring](test-bench/wiring.md) for electrical connections, [Components](test-bench/shopping-list.md) for the shopping list and [Inventory](test-bench/inventory.md) for parts on hand.

## Prototype 4

![Prototype 4 render showing the open pine electronics box with an inward-facing RGB strip beside the removable MDF course, with the LCD at the upper left and the buttons and yellow flipper indicators along the front.](./media/test-bench-prototype-4.webp)

<div class="doc-mockup-gallery doc-mockup-gallery--left">
  <figure>
    <img class="doc-mockup-image--natural" src="./media/test-bench-prototype-4-cad-controls.png" width="2069" height="2202" alt="FreeCAD view of Prototype 4 with transparent enclosure walls, showing two control holes on the front and a flipper button hole on the right side below the playfield." loading="lazy">
    <figcaption>FreeCAD view · enclosure controls</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-prototype-4-main-route.webp" width="740" height="580" alt="Arrows show the firing lane on the right and the route around the left side with the diverter closed. The lower return leads from the drain to the trough." loading="lazy">
    <figcaption>Main route · diverter closed</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-prototype-4-trap-route.webp" width="740" height="580" alt="With the diverter open, the ball takes the inner route past the planned ball trap and rejoins the lower return to the drain and trough." loading="lazy">
    <figcaption>Trap route · diverter open</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-prototype-4-electronics.webp" alt="Overhead render of the Prototype 4 electronics layout inside the open wooden box." loading="lazy">
    <figcaption>Electronics layout</figcaption>
  </figure>
  <figure>
    <a href="./media/test-bench-prototype-4-ball-loop.mp4" data-image-video aria-label="Play the ball launch and return animation">
      <img src="./media/test-bench-prototype-4-ball-loop.webp" width="420" height="392" alt="" loading="lazy">
    </a>
    <figcaption>Ball launch and return</figcaption>
  </figure>
</div>

<a href="./media/prototype-4-test-bench.FCStd" download>Download the editable Prototype 4 FreeCAD model</a>. The model groups the enclosure, removable floor and playfield separately.

The enclosure is **135 mm high with the lid closed**, including the **22 mm lid**. The open rim is **113 mm** above the outside bottom, and the inner liner sits **32 mm below the rim**. The rear liner is a flat **6 mm** MDF sheet. The lower rear corner of the tilted playfield meets its inside face. The top rear edge is level with the liner at **71 mm** above the inside base, with a **0.49 mm** horizontal gap at the top because of the square-cut edge. The rear stand sits against the liner and is **65 mm** high at the wall and about **64.2 mm** at its bevelled front edge. The front stand is nominally **35 mm** high at the front liner. The **368 × 368 × 6 mm** panel sits at about **4.7°**.

The upper-left LCD opening in the 6 mm playfield starts at 73 × 25 mm, with its nearest edges 24 mm from the left and 27 mm from the rear. The opening is sized from the Freenove LCD1602 front photo using its documented 80 × 36 mm PCB for scale. Measure the actual bezel and update the FreeCAD **LCD cutout setup** sheet before cutting the panel.

The editable **Control hole layout** sheet places seven numbered Ø12 mm pushbuttons in staggered rows of three and four, with Start, Fire and both flipper buttons below. The seventh numbered hole is reserved as a spare. Two Ø22 mm flipper lamps sit above the left and right flipper buttons. Ten Ø6 mm status indicators run along the front, 19 mm from the edge and 18 mm in front of the first button row, measured centre-to-centre. At the centres of the front button holes, the underside of the playfield is about 32 mm above the removable floor. Check the depth of the fitted buttons, including their terminals and wire bends, before drilling.

The centre angled guide pivots on a nominal 4 mm shaft through the playfield. The FreeCAD model includes a printable cradle with four flush M3 playfield fixings and a separate printable split-clamp crank. The cradle’s coil screw slots are 15 mm apart, with the nearer slot 8 mm from the front of the coil body. A thin steel link connects the crank to the coil’s 2 mm clevis pin and pivots at both ends so the plunger can travel in a straight line. The crank’s 12.93 mm pin spacing converts the nominal 10 mm stroke to 45.5° of swing. The cradle and its drill pattern were moved to match. A positional servo remains an alternative if the diverter needs different travel or holding behaviour.

The link is a 22.8 × 4.8 × 1.6 mm steel strip with rounded ends and Ø2.1 mm holes on 18 mm centres. One end fits into the coil’s 2 mm clevis slot. The model shows separate Ø2 mm rod pins, nominally 8 mm long at the clevis and 11 mm at the crank. Confirm the pin lengths against the actual hardware and retainers before cutting the rod.

The diverter rail has a 6.25 mm radius at both ends. Its pivot sits on the centreline of the fixed rail to its left. FreeCAD checks at 0.25° intervals from −15.5° closed to +30° open found minimum clearances of about 0.68 mm at the centre-left rail and the inner short riser. Before drilling the playfield, confirm the coil’s mounting threads, usable screw depth and clevis position on the physical part. Then check the printed fit and roll a ball through both routes to confirm the working stop positions.

<span id="powered-launch-gate-options"></span>

### How the ball course works

In the planned Prototype 4 course, a solenoid will fire the ball up the straight firing lane along the right edge of the playfield. Two parallel **12.5 mm square rails** leave **30 mm of clear width** for a **27 mm ball**. The FreeCAD model confirms the straight-lane clearance.

The firing-lane launcher model uses a side-mounted coil in a printable cradle below the playfield. The cradle has four clearance slots for the coil’s M3 screws on a 27.5 × 19.5 mm pattern. A steel striker connects to the coil’s clevis with a nominal Ø4 mm pin. Two printed guides keep its slide upright as the striker moves through a 5 × 27.7 mm slot to push the ball uphill.

FreeCAD clearance checks covered 81 positions over an assumed 20 mm pull stroke. The striker begins about 0.32 mm behind the seated ball. The closest point of the launcher assembly is about 2.1 mm above the removable floor. Measure the actual stroke, coil mounting offset and floor clearance, then test the slide by hand before cutting or drilling the playfield.

From the top of the lane, the ball will roll downhill under gravity, triggering sensors as it passes. A diverter will send the ball along an alternate route, and a ball trap will hold it temporarily before releasing it back onto the course.

The drain will return the ball to the trough, where sensors will count the balls. The full cycle from launch to drain will let the bench test how the app, game logic and Ball Management respond to sensor events and changes in the trough count.

The annotated views show the planned routes. The ball trap location and drain-to-trough connection are schematic.

## Prototype 3

The third prototype separates the removable MDF course from the electronics. The deeper box leaves more space for wiring beneath the insert. The render shows the original concept with a **10 mm locating rim** beneath the inward-facing LED strip.

![Prototype 3 render showing the open wooden box, electronics, LED strip and locating rim beside the lifted-out MDF course.](./media/test-bench-prototype-2.png)

<div class="doc-mockup-gallery">
  <figure>
    <img src="./media/test-bench-course-fitted.webp" alt="The pinball course fitted in the open wooden box, with LEDs around the inside rim." loading="lazy">
    <figcaption>Course fitted inside the box</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-course-lifted.webp" alt="The lifted-out course beside the open wooden box, exposing the electronics." loading="lazy">
    <figcaption>Course lifted out</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-course-branded.webp" alt="The fitted course with mint-green rails and a black enclosure bearing the Pinball CTL logo." loading="lazy">
    <figcaption>Black enclosure and mint-green rails</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-course-insert.webp" alt="Removable MDF course with a steel ball in the right-hand lane, ten blue buttons, a row of status lights and two yellow output lamps." loading="lazy">
    <figcaption>Removable MDF insert and controls</figcaption>
  </figure>
</div>

In the proposed powered layout, a solenoid launches the ball up the right-hand lane. A servo at the top turn selects the main route or the trap lane. The trap design places an electromagnet beneath the insert, with its face flush with the MDF. Both routes lead to the lower trough and return the ball to the launch lane.

### Box and course dry fit

The removable insert sits in the box with its front edge **20 mm lower** than the rear. A **6 mm perimeter wall** clears and protects the LED strip mounted inside the box.

The ball guide is marked out in pencil on the insert with **10 mm walls** and **30 mm clear width** between them. A 27 mm ball leaves 3 mm of total clearance in a straight lane at that width. The guide layout is provisional. A roll test will check the bends and the return into the launch lane. The trap still needs a catch-and-release test.

## Prototype 2

Prototype 2 used mapped hardware switches to exercise launch and drain handling in Ball and Game Management. With the controller unplugged, stale active readings stayed visible as unknown in the observation table.

The design used a **400 × 400 × 135 mm wooden box**, three 27 mm balls, a manual release gate, ten input buttons and two yellow output lamps.

### Manual release and return

1. Three balls queue in the front-left trough, at T1, T2 and T3.
2. The front ball is transferred by hand to the rear-right shooter pocket. The remaining balls roll forward.
3. The ball rests against the manual gate and blocks **Ready**. **Fire** is a separate input button.
4. The gate lifts **30 mm** to release the ball. Gravity takes it past Onfield, Bumper 1, the corner, Bumper 2 and Drain, back to the trough.

The bumper stations sensed the ball passing, and yellow lamps indicated MOSFET output activity. Players moved the ball from the trough to the shooter pocket by hand.

### Layout and illustrations

![Assembly with the ball course, LCD, blue input buttons, yellow output lamps and perimeter lighting.](./media/bench-course-front-right-v7.png)

The render shows the overall arrangement. The **dimensioned plan below shows component placement**. See the [complete wiring diagram](test-bench/wiring.md#complete-wiring-diagram) for electrical connections and the planned trap magnet branch.

![Dimensioned course and component-bay plan.](./media/bench-course-layout.png)

## Prototype 1

The original test box was built to exercise real hardware while developing Pinball CTL. The ESP32-S3 development board, buttons, status lights, RGB strip, LCD and breadboard made it possible to check input states and output behaviour from the application. The accelerometer provided a physical input for tilt testing.

<div class="doc-mockup-gallery">
  <figure>
    <img src="./media/test-bench-original-box.webp" alt="Original wooden test box with red and green front buttons, a breadboard and a lit RGB strip." loading="lazy">
    <figcaption>Original test box with buttons and RGB lighting</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-original-controls.webp" alt="Close-up of the ESP32-S3 board, LCD and breadboard on the original test box." loading="lazy">
    <figcaption>ESP32-S3, LCD and breadboard for trying new components</figcaption>
  </figure>
  <figure>
    <img src="./media/test-bench-original-interior.webp" alt="Original test box with the main compartment open, showing electronics and wiring." loading="lazy">
    <figcaption>Lift-off panel and accessible electronics compartment</figcaption>
  </figure>
</div>

The enclosure had two compartments. A closed compartment housed the mains power supply. The lift-off panel gave access to the low-voltage electronics, distribution rails and a serial adapter used for firmware updates. New components could be tried on the breadboard before being moved to a soldered board.

<div hidden>
<ul>
<li id="switch-event-performance"><a data-section-redirect href="../technical-notes/bridge-protocol.md#measure-on-the-bench">Switch-event performance</a></li>
<li id="400-event-load-target"><a data-section-redirect href="../technical-notes/bridge-protocol.md#sustained-load">400-event load target</a></li>
<li id="lighting-and-electrical-connections"><a data-section-redirect href="test-bench/wiring.md#lighting-and-electrical-connections">Lighting and electrical connections</a></li>
<li id="direct-sensor-connections"><a data-section-redirect href="test-bench/wiring.md#direct-sensor-connections">Direct sensor connections</a></li>
<li id="flipper-inputs-and-coil-output-lamps"><a data-section-redirect href="test-bench/wiring.md#flipper-inputs-and-coil-output-lamps">Flipper inputs and coil-output lamps</a></li>
<li id="led-strip-and-signal-interfaces"><a data-section-redirect href="test-bench/wiring.md#led-strip-and-signal-interfaces">LED strip and signal interfaces</a></li>
<li id="single-soldered-interface-board"><a data-section-redirect href="test-bench/interface-board.md#single-soldered-interface-board">Single soldered interface board</a></li>
<li id="board-layout-and-fitted-parts"><a data-section-redirect href="test-bench/interface-board.md#board-layout-and-fitted-parts">Board layout and fitted parts</a></li>
<li id="wiring-diagram-and-harness"><a data-section-redirect href="test-bench/interface-board.md#wiring-diagram-and-harness">Wiring diagram and harness</a></li>
<li id="copper-side-links"><a data-section-redirect href="test-bench/interface-board.md#copper-side-links">Copper-side links</a></li>
<li id="mounting-assembly-and-checks"><a data-section-redirect href="test-bench/interface-board.md#mounting">Board mounting</a></li>
<li id="power-and-host-connections"><a data-section-redirect href="test-bench/wiring.md#power-and-distribution">Power and host connections</a></li>
<li id="single-power-inlet"><a data-section-redirect href="test-bench/wiring.md#single-power-inlet">Single power inlet</a></li>
<li id="normal-mac-use-and-portable-pi-demos"><a data-section-redirect href="test-bench/wiring.md#usb-connection">USB connection</a></li>
<li id="amazoncouk-shopping-list"><a data-section-redirect href="test-bench/shopping-list.md#amazoncouk-shopping-list">Amazon.co.uk shopping list</a></li>
<li id="products"><a data-section-redirect href="test-bench/shopping-list.md#products">Products</a></li>
<li id="components-taken-from-the-electronics-kit"><a data-section-redirect href="test-bench/interface-board.md#board-layout-and-fitted-parts">Interface-board parts</a></li>
</ul>
</div>
