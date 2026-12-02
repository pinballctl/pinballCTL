# Modes

Use **Modes** in the control centre to create missions and timed challenges. Each mode defines how it starts, which shots or events advance it, and how it ends. A player’s completed missions can unlock other modes later in the same game.

<img src="./media/screenshot-feature-modes.webp" alt="Modes table with Settings and Remove icons on each row" style="width:100%;height:auto;">

## Prepare the inputs and cues

1. Name the switches or sensors in [Hardware](hardware.md). Confirm the expected events in **Logs → Events** or **Playfield → Live View**.
2. If you want an insert to light during a step, create a scene for that insert in [Lighting](lighting.md). Give a repeating objective scene a higher priority than the base scene and a compatible overlay policy. Save and **Sync Lighting**.
3. For sound, create cues in [Audio](audio.md). Use a Music cue for the mode soundtrack and an SFX, Voice, or Ambient cue for a step or completion sound.

## Create a mode

Select **Add Mode**. Select the **Settings** sliders icon at the right of an existing row to edit it. The drawer opens on **Settings**, where you can name the mode, set its availability, and choose its music. Use **Start**, **Steps**, and **Completion** to work through the rest of the setup. **Save Changes** applies the whole draft from any tab.

- **Time limit** is measured in playable seconds. Zero gives an untimed attempt. A pause or saved-ball wait suspends the clock.
- **Repeat in the same game** controls whether a player who completed the mode can play it again.

To remove a mode, select the trash icon on its row and confirm the removal.

### Choose how it starts

Open **Start** and select **Add Trigger** to add another event. Choose a **Mapped input**, **Game event**, or **Named event**, then pick the event and set its count. **Named event** lists mode results and events available in [Definitions](definitions.md). Add new custom events in [Definitions](definitions.md), then select them in the searchable event dropdown. The same choices are available for steps.

| Match | Behaviour |
| --- | --- |
| **Any trigger** | The first trigger to reach its configured count starts the mode. |
| **All triggers, any order** | Each trigger must reach its count. |
| **All triggers, in order** | Only the first outstanding trigger can advance the start sequence. |

Choose whether partial start progress resets at the end of a turn or carries across that player’s turns. A start trigger is consumed when the mode begins. Modes evaluates start eligibility when no mode is active. If two modes could start from the same event, the earlier saved mode takes precedence.

For example, add **Left ramp** with a count of 3 and **Top lane** with a count of 1, then select **All triggers, in order**. An early top-lane hit still behaves normally elsewhere in the game.

### Set up a target bank and a finishing shot

1. Open **Steps** and add one step for each of three mapped drop targets. Give each a count of 1 and set **Available when** to **At mode start**.
2. Add a fourth step for **Right orbit**. Set **Available when** to **After all selected steps** and select the three target steps.
3. Optionally assign a Lighting scene to a step. It plays while that step is available and clears when the step completes. If two available steps share a scene, it stays active until neither needs it. Add a **Step sound** for steps that leave the mode active. The finishing hit uses the mode’s **Completion sound**.
4. Open **Completion**. Leave **Finish when** at **All steps**, or select the orbit as the finishing step. Any prerequisite of that step must still be satisfied.

Other availability options cover the immediately previous step, any earlier step, and any selected earlier step. An event counts toward the first matching available step. Use a count on one step for repeated hits on the same shot.

**Mode music** takes over the Music bus while the mode runs. When the attempt ends, Audio restarts the interrupted track or the latest game track requested during the mode. A sound-effect cue can play while music continues. Leaving **Mode music** empty keeps the normal audio flow.

## Chain missions

Create a second mode, open **Start**, and select the first mode under **Requires completed modes**. All selected prerequisites must be complete for the current player.

- To let the player choose when to start, pick a mapped shot as the start trigger.
- To start immediately, choose **Named event** and select the first mode’s completion by name, for example **Drop Target Chase completed**.

A player can finish the first mission on one ball and start the second later. Other players have their own mission progress. A new game clears completions. A normal drain ends the active attempt. A saved ball preserves it within the same turn. Game end or recovery clears the active attempt and its cues.

## On completion

Open the mode’s settings drawer and select **Completion**.

- **Completion Scene** plays after Modes clears the objective lights. Choose a Lighting scene with **Stop** as its end behaviour for a celebration that returns to the underlying lights automatically. Save and sync the scene in Lighting.
- **Completion sound** plays on the finishing hit. Earlier steps can still play their own sounds.
- **Configure points in Scoring** opens **Base Points** with **Mode completion** as the source type and the current mode already selected. Set the desired award and select **Save Changes** in Scoring. Reopening the shortcut takes you to the existing matching award if one is already configured.

<img src="./media/screenshot-modes-completion.webp" alt="Mode completion settings with a Completion Scene, completion sound, and Configure points in Scoring" style="width:100%;height:auto;">

Ordinary switch scoring still applies. Successful attempts can earn the award and play the cues once. Timeout and drain skip the completion actions.

## Connect Rules

Rules can react to the mode’s published events. Open **Advanced event details** on the **Completion** tab to find the completion event code. For example, a mode with ID `drop_target_chase` publishes the following events.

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
