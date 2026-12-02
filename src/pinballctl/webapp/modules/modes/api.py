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
    modes = config.load(instance)
    return jsonify(
        ok=True, modes=modes, devices=list(devices.values()),
        namedEvents=_named_event_options(instance, modes),
        scenes=[{"id": row["id"], "name": row["title"]} for row in scenes],
        cues=[{"id": row["id"], "name": row["name"], "bus": row["bus"]} for row in cues],
        systemEvents=sorted(_system_event_index(load_registry()) | set(BALL_EVENTS + GAME_EVENTS)),
    )


def _named_event_options(instance, modes):
    from ..definitions.catalog import inventory, load_documents

    documents = load_documents(instance)
    documents["modes"] = modes
    entries, _ = inventory(instance, documents)
    return [{"event": row["code"], "label": row["title"]}
            for row in entries.values() if row["kind"] == "event"]


def _mode_catalog(instance):
    from ..rules import api as rules_api
    from pinballctl.runtime.audio.runtime import load_audio_config
    from pinballctl.runtime.modes import config

    return (config.catalog(rules_api._load_mapping_rows()),
            rules_api._lighting_scene_ids(),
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
            from ..definitions.catalog import load_documents, references, system_entries, validate_changes
            documents = load_documents(instance)
            previous_builtins = system_entries(instance, documents)
            documents["modes"] = modes
            removed = previous_builtins.keys() - system_entries(instance, documents).keys()
            for module, document in documents.items():
                for ref in references(module, document):
                    if (ref.kind, ref.code) in removed:
                        raise ValueError(f"{ref.code} is used by {ref.item}. Remove or replace the reference first.")
            validate_changes(instance, "modes", config.load(instance), modes)
            watches = runtime.observation_rules(instance, modes=modes)
            authored = rules_api._rules_path()
            if not authored.exists():
                rules_api._save_rules_list([])
            build_rules_pd_bytes(authored, extra_rules=watches)
            named_events = _named_event_options(instance, modes)
            config.write(instance, modes)
        return jsonify(ok=True, modes=modes, namedEvents=named_events, syncRequired=True)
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
