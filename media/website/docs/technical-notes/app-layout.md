# Pi Runtime

The Raspberry Pi runs the Flask admin webapp and the host runtime. In an editable checkout, machine data lives under `src/instance/`.

| Area | Location |
| --- | --- |
| CLI and systemd unit definitions | `src/pinballctl/cli.py` and `src/pinballctl/runtime/ops/service.py` |
| Flask application factory, authentication and module discovery | `src/pinballctl/webapp/` |
| Admin pages, routes and browser assets | `src/pinballctl/webapp/modules/` |
| Serial ownership, queue, RPC and bridge state | `src/pinballctl/runtime/bridge/` |
| Event ingress, dispatch and audit logging | `src/pinballctl/runtime/events/` |
| Rules registry, host evaluation and deployment compiler | `src/pinballctl/runtime/rules/` and `src/pinballctl/runtime/ops/rules_blob.py` |
| Game and credit transactions, Ball observations and Scoring | `src/pinballctl/runtime/game/`, `ball/` and `scoring/` |
| Audio, lighting, media and Godot supervision | `src/pinballctl/runtime/audio/`, `lighting/` and `media/` |
| Packaged Godot player | `src/pinballctl/runtime/godot/` |
| ESP32-S3 firmware | `src/firmware/` |
| Sample backglass projects and website | `media/backglass/` and `media/website/` |

## Cabinet services

| Unit | Runs |
| --- | --- |
| `pinball-web.service` | Gunicorn and the Flask admin webapp |
| `pinball-runtime.target` | The group containing the serial bridge and media supervisor |
| `pinball-bridge.service` | Serial connection, heartbeat, event ingress and ordered Pi-side rule work |
| `pinball-media.service` | Godot supervisor and display autoplay |

Use `pinballctl all start` for the stack or select `webapp`, `bridge` or `godot` to manage one process. On systemd, these commands control the installed units. `pinballctl webapp stop` closes the admin listener while the serial bridge and media supervisor keep running.

Manual mode starts each process directly. Starting Godot checks its control socket. Systemd installations use the installed units and their restart policies. [Development and Testing](../developer-guide/development.md#run-the-application)

## Trace a change

1. Start in the feature's web blueprint for an admin request. Most modules use `views.py` or `api.py`.
2. Follow the runtime function it calls. The request may update authored files, execute a manager transaction or queue a bridge command.
3. For ESP work, follow the framed command from `runtime/bridge/daemon.py` to `src/firmware/src/System.cpp` and the firmware protocol handler.
4. Check the acknowledgement for a sync or device command before relying on the result.

Hardware mappings, rules and presentation data are stored in their feature directories under the instance. Game, Ball and Scoring use `game/management.sqlite`. Built firmware is registered in the local ESPLink catalogue. Website sources and example backglass content live under `media/`. [Backup and restore](../user-guide/backup-restore.md) · [Godot runtime](../developer-guide/godot-runtime.md)

## Ingress and routing

The Events API and the private backglass interface submit through `runtime/events/ingress.py`. With the ESP connected, synthetic events enter host dispatch on the ESP confirmation. The bridge also supplies physical observations. Game and Ball publish committed lifecycle results through their outbox. The normalized context carries the event name, source and payload used to select routes.

| Route key | Scope |
| --- | --- |
| `all` | Every dispatched event |
| `event:<name>` | Exact event name |
| `system:<name>` | Known system event |
| `hardware:<deviceClass>:<eventType>` | Hardware source resolved through the saved mapping |
| `custom` | Recognised custom event |

The event registry and coverage endpoint describe registered routes and handlers. Inspect the event name and source in [Logs](../user-guide/logs.md) and check the trigger, mapping and action result when tracing rule execution. The Live View stream shows confirmed events when the ESP is connected. [USB Bridge](bridge-protocol.md#physical-and-live-view-inputs)

## Game-state ownership

Use `pinballctl.runtime.game.registry` for editor options, request validation and condition fields. Run `.venv/bin/python tests/tools/audit-management.py` to check action and command-handler coverage after changing the registry.

<span id="one-owner-per-value"></span>

| Owner | Authoritative values | Other modules |
|---|---|---|
| Game | Session, credits/partial units, policy, players, turn ID, logical ball, extra balls/save | Read snapshots; submit typed requests |
| Ball | Sensor evidence, zone counts/confidence, estimated in-play, pending movements, alerts | Submit trusted observations; request movements or reset location counts |
| Scoring | Per-player awards, combo state, multiplier, bonus finalisation, history/high scores | Run existing scoring configuration in the current committed turn |
| Modes | Mission qualification, step progress, deadlines and per-player completion | React to committed mode events |
| Rules | Custom flags/counters, trigger matching and reactions | Cannot write manager state or emit manager facts |
| ESP | Physical input observation, output execution, arming/recovery/watchdog/coil limits | Pi requests go through the existing framed safety path |
| Media/Audio/Lighting | Presentation | Consume committed events/read-model values |

LCD `GAME_STATUS` and the player, ball and credit overlays read committed manager state. Rules request changes through the typed command interface.

## Processes and transactions

```text
Bridge framed ingress -> bounded ordered host worker -> manager transaction
Web command API -------------------------------------> manager transaction
Rules typed request ---------------------------------> manager transaction

BEGIN IMMEDIATE -> check durable command ID -> validate policy
                -> update owned documents + Scoring calculation
                -> append result outbox -> store receipt -> COMMIT

One kernel-locked runtime coordinator -> timer checks + outbox dispatch
                                     -> existing EventBus / Event Manager / Rules
                                     -> presentation and published read model
```

SQLite serializes manager writes. If the writer exits before commit, SQLite rolls the transaction back. A repeat of the same command ID, parameters and authority returns the committed receipt. The runtime rejects attempts to reuse an ID with different data. Scoring and sensor observation use stable ingress identities, including physical source/sequence/ESP timestamp for physical retransmission.

A changed Linux kernel boot ID resets volatile game and ball state in one database transaction before manager workers start. The transaction records an unfinished session as interrupted, retires undelivered results from the prior boot, and preserves credit balances, completed history and high scores. A monotonic six-second settling window gates game start. Ball occupancy comes from fresh watched-input reports and bridge readback, including inputs already held when the ESP starts.

The coordinator uses a per-installation POSIX file lock. Other web/bridge processes can submit transactions and read state; only the lock holder dispatches timers/outbox. Kernel lock release permits takeover after death, and takeover on the same Linux boot marks an active game as requiring recovery.

The bridge receive loop submits database and scoring work to the ordered host executor. The executor admits up to 128 pending operations before the bridge requests overload recovery. Scoring applies a switch award before a following drain changes the turn. Delayed awards carry the turn ID captured at scheduling and are rejected once that turn has ended.

## Turn finalisation

Scoring's `finalize_turn` applies the configured fixed bonus once for the turn ID. The same transaction records `BALL_TURN_ENDED`, resolves extra-ball/player/ball precedence and publishes the next `BALL_TURN_STARTED`. Game history/high scores commit once per game ID. Scoring evaluates awards and combos against each player's private scoring document.

## Delivery and physical side effects

State and result intent commit together. Outbox delivery is **at least once**. Rules and Scoring use stable result IDs to deduplicate delivery. Audit IDs and state versions survive a retry. Third-party listeners must deduplicate effects they apply.

A physical release is deliberately **not retried** after an uncertain send. A durable receipt is reserved before RPC. A fresh `GET_RUNTIME_CLOCK` response supplies ESP time for the 250 ms `RULE_ACTIONS` guard. Rejection, missing clock support, timeout or restart enters game recovery. Coil arming and output limits remain ESP decisions. [Coil Safety](esp32-s3-firmware.md#coil-safety)

Physical sensor frames carry `physical:true`; host `EVENT_FIRE` frames carry `synthetic:true`. Only trusted physical ingress drives bound coins/start inputs or physical observations. The generic Events API rejects reserved names and internal metadata.

## Restart, restore and storage

`game/management.sqlite` contains separately owned documents, command receipts and committed outbox. Game, Ball and Scoring backups are logical partitions of this database. Restoring a partition stages a consistent SQLite copy, preserves unselected owner documents and publishes it through the existing restore journal/barrier. Physical evidence is invalidated, pending output/event work is cleared and an interrupted game enters recovery. Trusted coin/payment replay guards are unioned with existing guards so restoring an older balance cannot make the same settlement credit twice.

Modes uses the `modesProgress` document for the current game. Project backups carry the mode definitions separately and restore clears live mode progress.

The restore barrier covers manager transactions and dispatch. Snapshots include durable credits, configuration and scoring data. Physical occupancy must be observed again. Configuration changes are limited to idle or ended state. Manager input watches are included in the compiled blob on Rules Sync. After deployment, the ESP applies its normal automatic arming checks.

## Verify a runtime change

Run the management audit and the relevant tests in `tests/test_game_management.py`. Use an isolated instance to exercise start, drain and turn advancement, then compare Game and Ball events in **Logs → Events**. Validate switch polarity, timing, USB reconnect and mechanical arrival on the target machine before enabling release outputs.

## Shared interface styling

The webapp base template loads Bootstrap and `src/pinballctl/webapp/core/static/css/interface.css` for the shared palette, navigation, tables, forms and dialogs. Configuration dialogs can use `app-drawer` on an existing Bootstrap modal. Preserve dialog IDs, labels, dismissal controls and lifecycle handlers. Check both themes, keyboard dismissal and narrow screens when changing this layer.
