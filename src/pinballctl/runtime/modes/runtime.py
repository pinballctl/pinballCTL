"""Turn-bound mode transitions in the existing game transaction."""

import json
from uuid import uuid4

from pinballctl.runtime.backup.guard import guarded
from pinballctl.runtime.game import store
from pinballctl.runtime.modes import config
from pinballctl.runtime.rules import play_clock
from pinballctl.runtime.rules.runtime import _rule_matches_event

DOCUMENT = "modesProgress"


def progress(db, game):
    state = store.read(db, DOCUMENT, {})
    if not state or state.get("gameId") != game["gameId"]:
        return {"gameId": game["gameId"], "players": {}, "active": None}
    return state


def _publish(db, game, mode, result, **fields):
    ident = uuid4().hex
    name = config.event_name(mode["id"], result)
    payload = {
        "gameId": game["gameId"], "turnId": game["turnId"], "_turnId": game["turnId"],
        "playerId": game["currentPlayer"], "_rulesPlayerKey": play_clock.player_key(game),
        "_managerEventId": ident, "_eventId": ident, "modeId": mode["id"], **fields,
    }
    db.execute("INSERT INTO outbox(id,name,params,delivered,logged) VALUES(?,?,?,0,0)",
               (ident, name, json.dumps(payload)))
    return name, payload


def _matches(trigger, name, source, params):
    return _rule_matches_event({"triggers": [trigger]}, name, source, params)


def _available(mode, attempt):
    completed = set(attempt["completed"])
    available = []
    earlier = []
    for step in mode["steps"]:
        ident = step["id"]
        gate = step["gate"]
        if ident not in completed and (
            gate == "start"
            or gate == "previous" and earlier[-1] in completed
            or gate == "earlier" and completed.intersection(earlier)
            or gate == "any" and completed.intersection(step["requires"])
            or gate == "all" and completed.issuperset(step["requires"])
        ):
            available.append(step)
        earlier.append(ident)
    return available


def _scenes(steps):
    return sorted({step["scene"] for step in steps if step["scene"]})


def _start(db, game, state, player, modes, name, source, params, elapsed):
    for mode in modes:
        ident = mode["id"]
        if (not mode["enabled"] or not set(mode["requires"]).issubset(player["completed"])
                or not mode["repeat"] and ident in player["completed"]):
            continue
        hits = player["starts"].get(ident, [0] * len(mode["start"]))
        outstanding = [(index, trigger) for index, trigger in enumerate(mode["start"])
                       if hits[index] < trigger["hits"]]
        if mode["match"] == "ordered":
            outstanding = outstanding[:1]
        index = next((index for index, trigger in outstanding if _matches(trigger, name, source, params)), None)
        if index is None:
            continue
        hits[index] += 1
        player["starts"][ident] = hits
        ready = [count >= trigger["hits"] for count, trigger in zip(hits, mode["start"])]
        if not (any(ready) if mode["match"] == "any" else all(ready)):
            continue
        player["starts"].pop(ident)
        attempt = {"id": ident, "turnId": game["turnId"], "player": play_clock.player_key(game),
                   "completed": [], "hits": {}, "deadline": elapsed + mode["durationMs"] if mode["durationMs"] else 0}
        state["active"] = attempt
        _publish(db, game, mode, "STARTED", _modeEffects={"startScenes": _scenes(_available(mode, attempt)),
                                                         "music": mode["music"]})
        break


def _end(db, game, state, mode, reason, scenes, completion_cue=""):
    state["active"] = None
    effects = {"stopScenes": scenes, "releaseMusic": bool(mode["music"])}
    if reason == "completed":
        if mode.get("completionScene"):
            effects["startScenes"] = [mode["completionScene"]]
        if completion_cue:
            effects["cue"] = completion_cue
    return _publish(db, game, mode, "ENDED", reason=reason, _modeEffects=effects)


def _award(instance, db, game, scores, name, params):
    from pinballctl.runtime.scoring.runtime import _MANAGER_SINK, _calculate_manager_score
    from pinballctl.runtime.game.runtime import _event

    row = game["players"][game["currentPlayer"] - 1]
    score = scores.setdefault(row["id"], {"score": 0})
    token = _MANAGER_SINK.set(lambda event, fields: _event(db, game, event, fields))
    try:
        _calculate_manager_score(instance, score, name, "pi.modes", params)
    finally:
        _MANAGER_SINK.reset(token)


def listens(modes, name):
    return name in modes.events


def consume(instance, db, game, scores, name, source, params, ident, modes):
    waiting_to_launch = game["status"] == "PREPARING" and name in ("GAME_STARTED", "BALL_TURN_STARTED")
    if (game["status"] != "BALL_ACTIVE" and not waiting_to_launch) or params.get("_turnId") != game["turnId"]:
        return
    if not listens(modes, name):
        return
    if not db.execute("INSERT OR IGNORE INTO receipts VALUES ('modes',?)", (ident,)).rowcount:
        return
    state = progress(db, game)
    player_key = play_clock.player_key(game)
    player = state["players"].setdefault(player_key, {"completed": [], "starts": {}})
    elapsed = play_clock.elapsed(game, player_key, play_clock.now_ms())
    attempt = state["active"]
    if not attempt:
        _start(db, game, state, player, modes, name, source, params, elapsed)
    elif attempt["turnId"] == game["turnId"] and not waiting_to_launch:
        mode = next(mode for mode in modes if mode["id"] == attempt["id"])
        before = _available(mode, attempt)
        if attempt["deadline"] and elapsed >= attempt["deadline"]:
            _end(db, game, state, mode, "timeout", _scenes(before))
        else:
            step = next((step for step in before if _matches(step["trigger"], name, source, params)), None)
            if step:
                key = step["id"]
                hits = attempt["hits"].get(key, 0) + 1
                attempt["hits"][key] = hits
                if hits >= step["trigger"]["hits"]:
                    attempt["completed"].append(key)
                    after = _available(mode, attempt)
                    done = key == mode["finish"] if mode["finish"] else len(attempt["completed"]) == len(mode["steps"])
                    before_scenes, after_scenes = set(_scenes(before)), set(_scenes(after))
                    effects = {}
                    if not done:
                        effects = {"cue": step["cue"], "stopScenes": sorted(before_scenes - after_scenes),
                                   "startScenes": sorted(after_scenes - before_scenes)}
                    _publish(db, game, mode, "STEP_COMPLETED", stepId=key, _modeEffects=effects)
                    if done:
                        if mode["id"] not in player["completed"]:
                            player["completed"].append(mode["id"])
                        completed, payload = _publish(db, game, mode, "COMPLETED", stepId=key)
                        _award(instance, db, game, scores, completed, payload)
                        ended, end_payload = _end(db, game, state, mode, "completed", sorted(before_scenes),
                                                  completion_cue=mode.get("completionCue", step["cue"]))
                        _start(db, game, state, player, modes, completed, "pi.modes", payload, elapsed)
                        if not state["active"]:
                            _start(db, game, state, player, modes, ended, "pi.modes", end_payload, elapsed)
    store.write(db, DOCUMENT, state)


def transition(instance, db, before, game, scores, events, modes):
    state = progress(db, before)
    changes_turn = before["turnId"] != game["turnId"]
    stops_game = game["status"] in ("GAME_ENDED", "RECOVERY_REQUIRED")
    if changes_turn or stops_game:
        attempt = state["active"]
        if attempt:
            mode = next((mode for mode in modes if mode["id"] == attempt["id"]), None)
            if mode:
                reason = {"RECOVERY_REQUIRED": "recovery", "GAME_ENDED": "game_end"}.get(game["status"], "turn_end")
                _end(db, before, state, mode, reason, _scenes(_available(mode, attempt)))
        retained = {mode["id"] for mode in modes if mode["carryStart"]}
        for player in state["players"].values():
            player["starts"] = {key: hits for key, hits in player["starts"].items() if key in retained}
        if before["gameId"] != game["gameId"]:
            db.execute("DELETE FROM receipts WHERE consumer='modes'")
            state = progress(db, game)
        store.write(db, DOCUMENT, state)
    for name, source, payload, ident in events:
        if name == "GAME_STARTED":
            payload = {**payload, "_turnId": game["turnId"]}
        if ident and listens(modes, name) and payload.get("_turnId") == game["turnId"]:
            consume(instance, db, game, scores, name, source, payload, ident, modes)


@guarded
def tick(instance):
    modes = config.load(instance)
    if not modes:
        return
    with store.transaction(instance) as db:
        game = store.read(db, "game", {})
        if game.get("status") != "BALL_ACTIVE":
            return
        state = progress(db, game)
        attempt = state["active"]
        if not attempt or not attempt["deadline"]:
            return
        if play_clock.elapsed(game, attempt["player"], play_clock.now_ms()) >= attempt["deadline"]:
            mode = next(mode for mode in modes if mode["id"] == attempt["id"])
            _end(db, game, state, mode, "timeout", _scenes(_available(mode, attempt)))
            store.write(db, DOCUMENT, state)


def dispatch_effects(instance, params):
    from pinballctl.runtime.lighting.runtime import play_scene, stop_scene

    effects = params.get("_modeEffects", {})
    for scene in effects.get("stopScenes", []):
        stop_scene(scene, source="pi.modes")
    for scene in effects.get("startScenes", []):
        play_scene(instance, scene, source="pi.modes")
