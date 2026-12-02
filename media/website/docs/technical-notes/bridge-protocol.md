# USB Bridge

The Pi owns the ESP's USB serial connection through the bridge daemon. Each frame starts with a four-byte unsigned big-endian length. That length counts all bytes after the header, including the type byte when present. The firmware assembles partial reads and accepts payload lengths from 1 to 8,192 bytes.

During handshake, the bridge negotiates protocol v2. Untyped command frames carry UTF-8 JSON directly. A typed frame starts its payload with type 1 for JSON, type 2 for binary blob data, type 3 for diagnostic text or type 4 for a compact ESP event. Commands use JSON objects with a `cmd` field. Update firmware and the Pi bridge together for compact events.

## Commands and replies

| Command or response | Use |
| --- | --- |
| `HELLO`, `GET_INFO` | Negotiate protocol and discover controller identity and rules runtime support. |
| `EVENT_FIRE`, `EVT`, `EVENT_DROP` | Send a synthetic event and observe its acknowledgement or drop. |
| `BLOB_BEGIN`, binary chunks, `BLOB_END` | Transfer compiled mapping, rules or lighting data. Check the apply result and manifest. |
| `COIL_CONFIG`, `COIL_HEARTBEAT`, `COIL_STATUS` | Configure limits, prove bridge liveness and read the ESP's safety state. |
| `GET_INPUT_LEVELS`, `INPUT_LEVELS` | Read up to 16 watched input sources. |
| `GET_RUNTIME_CLOCK`, `RULE_ACTIONS` | Obtain current ESP time and submit time-limited Pi-side output decisions. |

Use bridge RPC and `reqId` for a correlated command response. Unsolicited status and event frames carry a message type in `t`. A heartbeat status updates the safety display. An explicit coil command needs its own correlated reply.

## Deployment

Hardware Sync first sends the coil limits, then applies the compiled mapping. Rules Sync sends `rules.pd`, which includes input watches needed by managers. Lighting uses its own compiled blob. A success requires firmware apply confirmation and an updated manifest entry. [Startup and sync](#startup-and-sync)

## Event provenance and safety

Physical input frames carry provenance, sequence, time, event name and type, rules version, and the electrical level and gesture duration when available. The bridge expands them to the usual `EVT` record with `physical:true` and full device observations for rules and logging. `EVENT_FIRE` confirmations use `synthetic:true`. Missing watched-input values leave occupancy unconfirmed.

### Compact event frames

The type 4 payload starts with flags, the rules version, a 32-bit sequence and a 32-bit ESP millisecond timestamp. An optional 32-bit gesture duration follows. All multibyte integers are big-endian. The source and event type are UTF-8 strings prefixed with a 16-bit byte length. The name is either another length-prefixed string or reconstructed from the type, source, or source and type joined by an underscore.

The flags use bits 0–1 for input level (0 unknown, 1 low, 2 high), bits 2–3 for the name form (0 literal, 1 type, 2 source plus type, 3 source), bit 4 for duration, and bit 5 for physical input. Bits 6–7 are reserved. Each device observation has a one-byte prefix length shared with the source, a one-byte state code and a length-prefixed suffix. State codes 1–6 correspond to Closed, Open, High, Low, Active and Inactive. Observations continue to the end of the frame. Every frame carries its own complete snapshot.

Diagnostic stream frames use the same type with physical provenance absent, an empty event type and rules version 0. The ESP retains physical events in order when the transmit queue is temporarily full. If the input buffer overflows, the ESP reports the number discarded in `EVENT_INPUT_LOSS` and the Bridge enters overload recovery. Expanded physical events appear in both the ESP raw log and the event audit log.

An ESP event reports which rules runtime version was active for that event. Version 3 applies supported local actions from mixed rules. Pi-side output decisions still go through `RULE_ACTIONS`, which validates timing and input state before sending an action through the coil policy. [Coil Safety](esp32-s3-firmware.md#coil-safety)

### Hardware Test

`HARDWARE_TEST` uses a browser-generated session ID and replies with `HARDWARE_TEST_STATUS` and the correlated request ID. `start` lists the applied driver's test actions and current state for each mapped device. `poll` renews the session and returns device status in the same order. It can also renew a lamp hold by device ID. `action` executes a supported driver test by device ID, and `stop` returns test outputs to idle. The ESP takes care of output cleanup when the session or a hold expires. This traffic uses bridge RPC and does not generate gameplay events.

## Physical and Live View inputs

1. The ESP debounces a physical switch and evaluates its local rules. It publishes the event with physical provenance and the input level when available.
2. The Playfield Live View tab submits a synthetic switch edge through the Events API. While connected, the bridge forwards it as `EVENT_FIRE`. The ESP evaluates the same eligible rules and returns the event confirmation.
3. The bridge sends confirmed events through the Pi's ordered host worker. The worker processes Game, Ball and Scoring, then selects matching Rules. It publishes the event for audio, presentation and other listeners and applies the selected actions. The scoring subscriber skips events that already went through the managers. Live View updates from the event stream. When the bridge is offline, the Events API can dispatch locally.
4. Only bridge-validated physical events can drive bound coin/start inputs and trusted Ball observations. The Pi publishes committed manager results for scoring, Rules and presentation.

## Where the actions run

Rules runtime version 3 keeps mixed rules in one authored definition. For a simple switch trigger, the ESP can run supported GPIO and lighting actions while the Pi runs audio or other host actions from the same event. The Pi uses the ESP's event acknowledgement to avoid resending locally owned actions.

Rules that need Pi-side conditions or trigger history wait for that evaluation. Output requests from the Pi still pass the ESP's freshness checks and coil safety policy. A controller acknowledgement confirms event handling. Bench observation is how you verify electrical output. [Coil Safety](esp32-s3-firmware.md#coil-safety)

## Read the timings

| Measurement | What it covers |
| --- | --- |
| Bridge queue wait | Time from a request entering the bridge queue until it is sent to the ESP. |
| Confirmation round trip | Time from sending a tracked event until the bridge receives its ESP response. |
| Event delivery latency | Queue wait and confirmation round trip together. |
| Host completion | Time from admission to the ordered Bridge worker through its processing, including queue delay. |
| Live View response | The trip through the configured event pipeline, plus browser event-stream delivery and rendering. |

ESP confirmation indicates event handling. Use a measurement at the hardware to check switch-to-output timing. The bridge bounds outstanding tracked events by the window advertised by firmware, up to 16. Its latency history uses the most recent 256 confirmed round trips.

## Scoring notifications

Scoring notifications stay local when neither authored nor confirmed deployed rules reference them. When forwarding is needed, the bridge sends compact trigger data and retains the full host payload for downstream processing. An echo can trigger dependent rules without repeating the original scoring or presentation notification.

## Startup and sync

The bridge discards activations queued before startup or reconnection is ready. Hardware Sync drains in-flight events before coil configuration, mapping transfer and accelerometer configuration. During the exclusive serial work, new activations are discarded. Releases remain eligible after the transfer, and the planned wait is excluded from their normal send budget. When the heartbeat and deployment checks pass, the ESP can arm. [Coil Safety](esp32-s3-firmware.md#coil-safety)

## Overload and recovery

A gameplay queue wait over **100 ms**, or a pending confirmation over **250 ms**, triggers the overload path. The bridge stops new activations and requests that the ESP pause rules and disarm. Releases remain eligible to clear held state.

An isolated delivery overload can recover after at least two seconds and a continuous quiet second with the queues drained. The ESP acknowledges recovery while disarmed, then runs automatic arming checks. Inputs held across the pause must release and press again. Discarded activations are never replayed.

Three overloads within 60 seconds, an unconfirmed recovery or a firmware fault can leave the system disarmed. The **Reset overload** diagnostic handles bridge recovery. A latched ESP safety fault needs its own reset. Logs record `PLATFORM_OVERLOAD`, `PLATFORM_OVERLOAD_FAULT` and `PLATFORM_OVERLOAD_RECOVERED`.

## Measure on the bench

With coil power disconnected, compare a Live View event with the ESP acknowledgement and check for queue growth or drops. The bridge diagnostic under `tests/tools/bridge-load-test.py` can exercise bounded delivery and ECHO round trips. Choose a diagnostic event that has no rule actions and use an isolated instance when testing load. [Performance guide](../user-guide/performance.md)

For a physical switch, measure the input edge to a firmware-driven output separately from the input edge to a Pi-driven output, sound or display update. Record physical wire bytes per second and host queue depth during bursts. On a 460800-baud UART with 8N1 framing, a 94-byte frame takes about 2.0 ms to transmit before USB adapter and host delays. Frame size varies with the source, event name and device observations. Native USB has different timing.

Count received and successfully processed events separately. Use the firmware input-drop, missing-sequence, repeated-sequence, host-drop and frame-error counters to distinguish a slow worker from a loss on the inbound path. Missing sequence and firmware-drop counts can describe the same loss. [Performance guide](../user-guide/performance.md#metric-cards)


<span id="400-event-load-target"></span>

### Sustained load

The host replay target is 400 physical events per second. Use both evenly spaced input and bursts, with scoring, Rules, event logging and the Performance page active. Compare incoming and completed rates, queue depth and loss counters. Simulated serial exercises host processing. Use the [Test Bench](../developer-notes/test-bench.md) to measure physical USB transfer, Raspberry Pi storage performance and switch-to-output timing.
