# Definitions

Open **Definitions** from the menu to find the codes used by Rules, Modes, Scoring and Media. Use the **Custom** and **System** tabs to switch between values you define and values supplied by a module. Definitions remembers the selected tab when you refresh. Search either tab by title, token or description, and use **All types** to filter by a definition type. The **Token** column displays codes in uppercase. For case-sensitive integrations, hover over the token to see its saved spelling.

<img src="./media/screenshot-definitions.webp" data-source='{"url":"/login","next_url":"/definitions/","click":[{"action":"type","selector":"input[name=\"username\"]"},{"action":"type","selector":"input[name=\"password\"]"},{"action":"click","selector":"button[type=\"submit\"]","wait_for":"[data-menu-toggle]"}],"wait_for":"#definition-list-custom tr","dark_mode":true,"with_frame":false,"target":"#definitions-workspace","target_padding":12}' alt="Custom Definitions tab with icon actions for usage, editing and deleting">

## Create and reuse a name

In **Custom**, select **Add Definition**, then choose a type in the dialog. Give it a stable code such as `JACKPOT_COLLECTED`, a short title and an optional description. Choose a scope for flags, counters and timers. Timers also need a duration and clock. See [State and timers](rules.md#state-and-timers) for scope and clock behaviour.

## Search a definition dropdown

1. Open a definition dropdown in an editor. It lists every definition available for that field.
2. Type a title, code or prefixed token in **Type to filter**. For example, open a **Flag** condition in Rules and type **Enabled** or `SYSTEM_ENABLED`. The results show **Enabled**.
3. Select the result, or use the arrow keys and **Enter**. Press **Escape** to close the list and keep the current selection.

To add a missing item, use **Definitions → Add Definition**, then return to the editor to select it. The Definitions usage panel shows the token and, for flags, counters and timers, the scope.

System choices depend on the field. **Ball in play** (`GAME_BALL_ACTIVE`) is a condition value. **Ball launched** (`BALL_LAUNCHED`) is a trigger event owned by Ball Management. Ball confidence conditions offer **Confirmed** (`BALL_CONFIRMED`), **Inferred** (`BALL_INFERRED`) and **Unknown** (`BALL_UNKNOWN`).

Built-in tokens use an owner prefix, such as `BALL_`, `GAME_`, `SYSTEM_`, `GODOT_`, `MEDIA_`, `MODE_` or `SCORE_`. The picker saves the underlying code expected by the runtime. For example, choosing **UI accept** sends Godot the action `ui_accept`, and choosing **Score** uses the backglass placeholder `{{SCORE}}`.

## Find and replace saved references

Definitions discovers names already present in saved configuration, including disabled entries. Discovery preserves the original code and meaning. Use the pencil icon to edit a definition in the sidebar. You can give a discovered entry a title or description there. For an event emitted by a Godot script or another external integration, mark it as supplied externally.

Select the link icon to open **Where used** in the sidebar. The sidebar shows the description, the owner of a built-in value and the saved items that listen for, emit, check or update a code. Repeated references in the same panel appear together. Follow the link to open the referenced editor or view. Base Points entries in Scoring appear under the event or mode completion they award.

In **Where used**, select **Replace references**, choose the intended definition and preview the references before you apply the change. End the current game before applying. Follow the displayed **Sync Rules** step when required. System definitions are protected. A custom definition can be deleted after its saved references and any external producer declaration have been removed.

The usage list covers saved references in pinballCTL. Independently authored Godot scripts and integrations can construct names at runtime, so declare their event names, actions or text tokens when you connect them to the application.
