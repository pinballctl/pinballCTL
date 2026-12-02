# ESP32-S3 Firmware

The ESP32-S3 reads mapped inputs, evaluates supported local rules, drives outputs and enforces coil safety. In `src/firmware/src/`, `System.cpp` receives framed commands, `protocol/` handles commands and deployment, `runtime/` handles rules and lighting, `drivers/` implements devices and `safety/` enforces coil policy. The [USB Bridge](bridge-protocol.md) supplies configuration, host decisions and heartbeats.

## Coil safety

The ESP32-S3 decides when configured coils can operate. The Pi bridge supplies a heartbeat and deploys the settings you save in Hardware. The Dashboard reports the ESP's state in the **ESP32** card, and Hardware shows the reported fault reason.

### Configure each coil

In Hardware, assign the pin to **Coil** and open its driver settings. **Coil operation** defaults to **Disabled**. Enabling it makes that output eligible when the ESP is armed. **PIN Safe** is the electrical off level, either HIGH or LOW, and must match the driver circuit. Rule ON and OFF requests describe activation and release.

Save the mapping on the Pi, then use **Sync to ESP**. Hardware Sync applies and checks the coil configuration before deploying the mapping. For driver modes and limits, follow [Coil operating modes](#coil-operating-modes).

### Automatic arming

On startup and after deployment, the ESP waits for the coil configuration and PIN Safe levels to agree with the mapping. It also requires loaded rules, a healthy firmware loop and safety timer, about one second of fresh bridge heartbeats, elapsed cooldowns, and at least one enabled primary coil output. The admin webapp and game start control are independent of arming.

The bridge normally sends a challenge-response heartbeat every **250 ms**. After **one second** without a valid heartbeat, the ESP disarms and drives configured outputs to PIN Safe. When the heartbeat returns, the ESP runs the arming checks again. Recovery clears stale gestures so arming itself leaves the coils off.

| Dashboard state | Meaning |
| --- | --- |
| **Armed** | The ESP can accept eligible output actions for enabled channels. |
| **Disarmed** | The ESP has inhibited coil activation and holds configured coil outputs at PIN Safe. |
| **Fault** | The ESP reports a latched safety fault. Check the reason in Hardware. |
| **Unknown** | The Dashboard has no fresh safety report from the ESP. |

### Routine input and latched faults

A press during a coil's cooldown is discarded. A fresh press can fire after the interval, and other coils remain available. Holding a button follows the configured driver mode and its hard limits. Repeated activation requests cannot extend an existing pulse or hold.

Firmware watchdog trips, overlong pulses or holds, invalid pulse requests and some invalid coil configurations latch a fault. Correct the cause before issuing an explicit fault reset or restarting the ESP. A direct firmware `DISABLE` command inhibits arming for the rest of that ESP boot. The dashboard badge is read-only.

Hardware and rules sync disarm the ESP while deployment runs. The bridge drains outstanding event confirmations and suppresses stale presses during startup and transfer. Genuine event delivery stalls still trigger the [bridge overload checks](bridge-protocol.md#overload-and-recovery).

### Bench verification

Start with coil power disconnected. Check the configured PIN Safe levels, the enabled and disabled channels, and press/release behavior. Test quick taps and a brief bridge interruption, then confirm that the ESP disarms and rearms without replaying old presses. The driver and power circuit need a safe off state during reset and before firmware configures the GPIO.

Bench checks with LEDs can validate response and recovery. Choose coil limits for the actual coil and driver, then verify pulse timing, hold behavior, current, temperature and shutdown under load on the target machine. Use a suitable driver, fusing and protection for the circuit. [Firmware regression checks](#firmware-regression-checks)

## Coil operating modes

The Default coil driver starts in **Pulse only** mode with **Coil operation**
disabled, a **10 ms normal pulse**, a **20 ms hard pulse limit**, and **1,000 ms
cooldown**. Select the operating mode and limits for the actual coil and driver.

| Mode | Rule ON | Rule OFF |
|---|---|---|
| Pulse only | Run the configured pulse, then turn off automatically | Stop immediately |
| Pulse + PWM hold | Initial pulse, then configured PWM duty | Stop both pulse and hold |
| Separate power and hold | Pulse the power winding, turn it off, then energize the linked hold winding | Turn both windings off |
| Continuous duty | Activate an explicitly continuous-rated output | Turn off |
| Hold winding | Independent activation is rejected; controlled by the paired power pin | Release the whole pair |

A **PULSE** rule always performs a finite pulse without entering hold, including
on a hold-capable primary output. Its duration must not exceed the hard pulse
limit. A hold or continuous timeout latches a fault and shuts all coils down. Hold time is measured after the initial pulse; continuous time
is measured from activation. Limits range from 1–1,000 ms for a pulse and
1–60,000 ms for hold/continuous activation. Cooldown is 1–60,000 ms and must be
at least the hard pulse limit.

For a paired coil, configure one pin as **Hold winding**, then select it in the
power pin's **Separate power and hold** options. Configure both rows before
saving. Each retains its own PIN Safe and cooldown; the assembly's hold limit
cannot exceed the secondary winding's limit. Both must be enabled before the
primary can be enabled. Only the primary appears as an output in the rules
editor. Sharing a hold winding between assemblies is rejected.

PWM has no assumed safe duty: its default is **0%**, and enabling PWM hold
requires choosing 5–95% in 5% steps. Default firmware supports 50, 100, 250 and
500 Hz using a 100 µs interrupt tick. Verify current separately from switching duty.
A board with internal pulse/hold control requires a dedicated driver.

The firmware enforces arming, pin ownership, deadlines, cooldown and host/loop
watchdogs independently of rule timers. Removing a reserved coil pin or changing
its PIN Safe during a live boot is rejected. Native policy tests and ESP32-S3
compilation do not qualify the electrical hardware: actual PWM timing, current,
thermal behaviour and shutdown under load still need hardware validation.

## Firmware regression checks

Disconnect real coils and use appropriate bench loads for initial verification.

| Area | What to check |
| --- | --- |
| Boot and mapping | `MAP_BOOT` reports `ok`. The `DRIVER_WIRING` report lists the expected number of bindings and the resolved target, function, driver and implementation. |
| Buttons | Verify press, release and click events, the configured double-click window, and held timing and repeats. Exercise stale input and recovery. |
| LCD | Verify SDA/SCL mapping, both lines and column truncation. Check the configured backlight timeout and wake on `LCD_SET`. |
| Outputs | Verify driver selection, PIN Safe, arming and disarming, pulse and hold limits, cooldown, watchdogs and recovery. Check physical inputs and synthetic events according to their allowed rule paths. |

Run the native tests under `tests/firmware/` for policy and framing changes. Measure switch timing and verify the actual current, temperature and shutdown response before commissioning physical loads. [Development and Testing](../developer-guide/development.md#validation)
