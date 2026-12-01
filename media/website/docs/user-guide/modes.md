# Modes

Use **Modes** in the control centre to create missions and timed challenges. Each mode defines how it starts, which shots or events advance it, and how it ends. A player’s completed missions can unlock other modes later in the same game.

<img src="./media/screenshot-feature-modes.webp" alt="Modes table with the Drop Target Chase settings drawer open" style="width:100%;height:auto;">

## Prepare the inputs and cues

1. Name the switches or sensors in [Hardware](hardware.md). Confirm the expected events in **Logs → Events** or **Playfield → Live View**.
2. If you want an insert to light during a step, create a scene for that insert in [Lighting](lighting.md). Give a repeating objective scene a higher priority than the base scene and a compatible overlay policy. Save and **Sync Lighting**.
3. For sound, create cues in [Audio](audio.md). Use a Music cue for the mode soundtrack and an SFX, Voice, or Ambient cue for a step sound.

## Create a mode

Select **Add Mode**. Use the Settings button on an existing row to edit it. All the settings are in one drawer.

- **Time limit** is measured in playable seconds. Zero gives an untimed attempt. A pause or saved-ball wait suspends the clock.
- **Repeat in the same game** controls whether a player who completed the mode can play it again.
- **Completion** can require all steps or a selected finishing step. Any prerequisite of the finishing step must still be satisfied.

### Choose how it starts

Add one or more triggers under **Start when**. Choose a mapped input and event, an existing system event, or enter a named event. Set the count for each trigger.

| Match | Behaviour |
| --- | --- |
| **Any trigger** | The first trigger to reach its configured count starts the mode. |
| **All triggers, any order** | Each trigger must reach its count. |
| **All triggers, in order** | Only the first outstanding trigger can advance the start sequence. |

Choose whether partial start progress resets at the end of a turn or carries across that player’s turns. A start trigger is consumed when the mode begins. Modes evaluates start eligibility when no mode is active. If two modes could start from the same event, the earlier saved mode takes precedence.

For example, add **Left ramp** with a count of 3 and **Top lane** with a count of 1, then select **All triggers, in order**. An early top-lane hit still behaves normally elsewhere in the game.

### Set up a target bank and a finishing shot

1. Add one step for each of three mapped drop targets. Give each a count of 1 and set **Available when** to **At mode start**.
2. Add a fourth step for **Right orbit**. Set **Available when** to **After all selected steps** and select the three target steps.
3. Optionally assign a Lighting scene and completion sound to each step. The scene plays while the step is available. Completing that step clears its scene and plays its sound. When two available steps share a scene, it stays active until neither needs it.
4. Leave **Completion** at **All steps**, or select the orbit as the finishing step.

Other availability options cover the immediately previous step, any earlier step, and any selected earlier step. An event counts toward the first matching available step. Use a count on one step for repeated hits on the same shot.

**Mode music** takes over the Music bus while the mode runs. When the attempt ends, Audio restarts the interrupted track or the latest game track requested during the mode. A sound-effect cue can play while music continues. Leaving **Mode music** empty keeps the normal audio flow.

## Chain missions

Create a second mode and select the first under **Requires completed modes**. All selected prerequisites must be complete for the current player.

- To let the player choose when to start, pick a mapped shot under **Start when**.
- To start immediately, copy the first mode’s completion event from the Modes table and use it as a **Named Event** start trigger in the second mode.

A player can finish the first mission on one ball and start the second later. Other players have their own mission progress. A new game clears completions. A normal drain ends the active attempt. A saved ball preserves it within the same turn. Game end or recovery clears the active attempt and its cues.

## Connect scoring and Rules

To award completion points, use **Scoring → Base Points**, choose **Event**, and enter the completion event shown in the Modes table. Set the award and save. Ordinary switch scoring still applies. A missed or cancelled attempt does not emit the completion event.

Rules can react to the mode’s published events. For a mode with ID `drop_target_chase`, the event names are:

- `MODE_RESULT_DROP_TARGET_CHASE_STARTED`
- `MODE_RESULT_DROP_TARGET_CHASE_STEP_COMPLETED`
- `MODE_RESULT_DROP_TARGET_CHASE_COMPLETED`
- `MODE_RESULT_DROP_TARGET_CHASE_ENDED`

Choose a **Custom** trigger in Rules for those events. The step completion includes the step ID, and the end event includes the reason. If start qualification needs a flag, a timed trigger group, or another Rules condition, configure that in [Rules](rules.md) and emit a separate named event for the mode to listen for.

## Save and test

1. Save while the game is idle or ended. Use **Rules → Sync Rules** so physical mode inputs are watched by the ESP, including inputs used only in Modes.
2. Start a test game. Check the active mode and the current player’s completions on the Modes page. Check **Logs → Events** for the start, step, completion, and end events.
3. Test completion, timeout, and a drain. For a mission chain, verify that another player’s progress cannot unlock the mode.

Project backups include mode definitions. Include Hardware, Lighting, and Audio when those definitions reference mapped inputs or cues you need at the destination. Transferring a project does not transfer live mission progress.
