# Overview

The test bench provides physical inputs and visible outputs for testing Ball Management, Scoring and event handling. The current Prototype 4 layout pairs a removable MDF playfield with an electronics bay in a wooden enclosure. The console layout includes an LCD, input buttons and yellow flipper output indicators. See [Wiring](test-bench/wiring.md) for electrical connections, [Components](test-bench/shopping-list.md) for the shopping list and [Inventory](test-bench/inventory.md) for parts on hand.

## Prototype 4

![Prototype 4 render showing the open pine electronics box with an inward-facing RGB strip beside the removable MDF course, with the LCD at the upper left and the buttons and yellow flipper indicators along the front.](./media/test-bench-prototype-4.webp)

<div class="doc-mockup-gallery doc-mockup-gallery--left">
  <figure>
    <img src="./media/test-bench-prototype-4-electronics.webp" alt="Overhead render of the Prototype 4 electronics layout inside the open wooden box." loading="lazy">
    <figcaption>Electronics layout</figcaption>
  </figure>
</div>

<a href="./media/prototype-4-test-bench.FCStd" download>Download the editable Prototype 4 FreeCAD model</a>. The model groups the enclosure, removable floor and playfield separately.

<span id="powered-launch-gate-options"></span>

### How the ball course works

In the planned Prototype 4 course, a solenoid will fire the ball up the straight firing lane along the right edge of the playfield. Two parallel **12.5 mm square rails** leave **30 mm of clear width** for a **27 mm ball**. The FreeCAD model confirms the straight-lane clearance.

From the top of the lane, the ball will roll downhill under gravity, triggering sensors as it passes. A diverter will send the ball along an alternate route, and a ball trap will hold it temporarily before releasing it back onto the course.

The drain will return the ball to the trough, where sensors will count the balls. The full cycle from launch to drain will let the bench test how the app, game logic and Ball Management respond to sensor events and changes in the trough count.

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
