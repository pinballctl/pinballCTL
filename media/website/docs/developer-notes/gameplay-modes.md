# Gameplay Modes

## Decision

Modes has its own control centre entry and Settings drawer. Gameplay modes run on the Pi in the existing ordered event path. Game Management supplies the session, player, and turn identity. Modes owns qualification, step availability, deadlines, and completed missions. Rules contributes the event catalog and matching primitives and can publish a named event for qualifications that need a more complex trigger group or condition. Scoring, Lighting, and Audio retain responsibility for awards and playback. Modes and Scoring display the configured mission name when selecting its completion. Both continue to use the stable result event internally so renaming a mission preserves its links and awards.

We considered expressing missions entirely as generated Rules. A Ramp Run trial needed five lifecycle rules and four per-player state definitions, with ordering and cleanup duplicated in the configuration. A dedicated runtime gives missions a single place to own that state. An earlier editor prototype placed settings behind another button on each step. The implemented drawer keeps each step editable inline.

A single scrolling form made it hard to find individual settings. The drawer follows the Rules editor with tabs for Settings, Start, Steps, and Completion. Start groups triggers and prerequisite missions. Steps keeps objectives editable inline. Completion groups finishing criteria, cues, and the Scoring shortcut. One draft spans the tabs and the footer saves it together. When an invalid field blocks a save, the editor opens its tab.

Mode removal lives beside Settings on each overview row, where the confirmation names the mode being removed.

## Storage and event order

Authored settings live in `modes/modes.json`. The runtime maintains a separate `modesProgress` document in the existing `game/management.sqlite` database. A stable player key scopes completions to their owner even when displayed player numbers change. The active attempt carries the original turn ID.

A completing input updates mode state, evaluates its scoring award, and records result events in the existing outbox before the transaction commits. That places a valid last shot before the following drain and gives subsequent missions the committed result. Delivery can retry, so consumers use the original event identity. The ESP only needs input watches and the existing output commands. The music handoff is owned by the Audio runtime.

## Completion cues and awards

A finishing hit has one mode-level completion sound. The completion scene uses the Lighting module’s configured end behaviour and starts after the objective scenes are stopped. The Scoring shortcut opens an editable award for the existing mode result event. The operator saves points in Scoring, which remains the owner of point awards.

## Verification

Use the game and mode unit tests for ordered starts, per-player chaining, early shots, deadlines, and duplicate input. Verify real switch-to-cue latency, lighting priorities, and music handoff on the target Pi and ESP before relying on the timing in play.
