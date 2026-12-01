from flask import current_app, jsonify, request

from pinballctl.runtime.game import runtime

from . import api_bp


@api_bp.get("/")
def modes_catalog():
    from pinballctl.runtime.events.ingress import _system_event_index, load_registry
    from pinballctl.runtime.game.registry import BALL_EVENTS, GAME_EVENTS
    from pinballctl.runtime.modes import config

    instance = current_app.instance_path
    devices, scenes, cues = _mode_catalog(instance)
    return jsonify(
        ok=True, modes=config.load(instance), devices=list(devices.values()),
        scenes=[{"id": row["id"], "name": row.get("name") or row["id"]} for row in scenes],
        cues=[{"id": row["id"], "name": row["name"], "bus": row["bus"]} for row in cues],
        systemEvents=sorted(_system_event_index(load_registry()) | set(BALL_EVENTS + GAME_EVENTS)),
    )


def _mode_catalog(instance):
    from ..rules import api as rules_api
    from pinballctl.runtime.audio.runtime import load_audio_config
    from pinballctl.runtime.lighting.runtime import load_lighting_config
    from pinballctl.runtime.modes import config

    return (config.catalog(rules_api._load_mapping_rows()),
            load_lighting_config(instance).get("scenes", []),
            load_audio_config(instance).get("cues", []))


@api_bp.post("/")
def save_modes():
    from pinballctl.runtime.backup.guard import access
    from pinballctl.runtime.game import store
    from pinballctl.runtime.modes import config
    from pinballctl.runtime.ops.rules_blob import build_rules_pd_bytes
    from ..rules import api as rules_api
    from ..rules.wizards.api import rules_lock

    instance = current_app.instance_path
    body = request.get_json(silent=True)
    try:
        with access(instance), rules_lock(), store.event_transaction(instance) as db:
            game = store.read(db, "game", runtime.initial())
            if game["status"] not in ("IDLE", "GAME_ENDED"):
                return jsonify(ok=False, error="End the current game before editing modes."), 409
            if not isinstance(body, dict):
                raise ValueError("Invalid Modes configuration.")
            if body.get("previous") != config.load(instance):
                return jsonify(ok=False, error="Modes changed in another session. Reload and try again."), 409
            devices, scenes, cues = _mode_catalog(instance)
            modes = config.validate(body.get("modes"), devices, {scene["id"] for scene in scenes},
                                    {cue["id"]: cue["bus"] for cue in cues})
            watches = runtime.observation_rules(instance, modes=modes)
            authored = rules_api._rules_path()
            if not authored.exists():
                rules_api._save_rules_list([])
            build_rules_pd_bytes(authored, extra_rules=watches)
            config.write(instance, modes)
        return jsonify(ok=True, modes=modes, syncRequired=True)
    except (ValueError, TypeError, KeyError) as exc:
        return jsonify(ok=False, error=str(exc)), 400



@api_bp.get("/progress")
def modes_progress():
    from pinballctl.runtime.game import store
    from pinballctl.runtime.modes import config, runtime as modes_runtime
    from pinballctl.runtime.rules import play_clock

    instance = current_app.instance_path
    modes = {mode["id"]: mode for mode in config.load(instance)}
    with store.transaction(instance, write=False) as db:
        game = store.read(db, "game", runtime.initial())
        state = modes_runtime.progress(db, game)
    player = state["players"].get(play_clock.player_key(game), {})
    attempt = state["active"]
    active = None
    if attempt and attempt["id"] in modes:
        mode = modes[attempt["id"]]
        active = {"name": mode["name"], "completed": len(attempt["completed"]), "steps": len(mode["steps"])}
    completed = [modes[key]["name"] for key in player.get("completed", []) if key in modes]
    return jsonify(ok=True, active=active, completed=completed)
