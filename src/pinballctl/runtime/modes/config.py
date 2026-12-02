"""Authored gameplay modes and their shared Rules event references."""

import json
import re
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

from pinballctl.runtime.rules.hardware import build_hardware_devices

RESULT_PREFIX = "MODE_RESULT_"
KEY = re.compile(r"[a-z][a-z0-9_]{0,31}")
EVENT = re.compile(r"[A-Z][A-Z0-9_]{0,95}")


def filename(instance):
    return Path(instance) / "modes" / "modes.json"


class Definitions(list):
    def __init__(self, modes=()):
        super().__init__(modes)
        self.events = frozenset(
            trigger["event"] for mode in self if mode["enabled"]
            for trigger in [*mode["start"], *(step["trigger"] for step in mode["steps"])]
        )


EMPTY = Definitions()


@lru_cache(maxsize=12)
def _read(path, mtime, size):
    return Definitions(json.loads(path.read_text(encoding="utf-8")))


def load(instance):
    path = filename(instance)
    try:
        info = path.stat()
    except FileNotFoundError:
        return EMPTY
    return _read(path, info.st_mtime_ns, info.st_size)


def write(instance, modes):
    path = filename(instance)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(modes, stream, indent=2)
            stream.write("\n")
            stream.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def event_name(mode_id, result):
    return f"{RESULT_PREFIX}{mode_id.upper()}_{result}"


def completion_options(modes):
    return [
        {"id": mode["id"], "name": mode["name"], "eventName": event_name(mode["id"], "COMPLETED")}
        for mode in modes
    ]


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _key(value):
    _require(isinstance(value, str) and KEY.fullmatch(value), "Use a stable ID of up to 32 lowercase letters, digits or underscores.")
    return value


def _choice(value, choices, label):
    _require(value in choices, f"Invalid {label}.")
    return value


def _references(value, allowed, label):
    _require(isinstance(value, list) and all(isinstance(key, str) and key in allowed for key in value),
             f"Choose valid {label}.")
    return list(dict.fromkeys(value))


def _trigger(row, devices):
    _require(isinstance(row, dict), "Invalid trigger.")
    kind = _choice(row.get("type"), ("hardware", "system", "custom"), "trigger type")
    hits = row.get("hits", 1)
    _require(type(hits) is int and 1 <= hits <= 999, "Trigger count must be between 1 and 999.")
    event = row.get("event", "")
    result = {"type": kind, "hits": hits}
    if kind == "hardware":
        source = row.get("source")
        fn = row.get("fn")
        device = devices.get(source) if isinstance(source, str) else None
        _require(device is not None and fn in device["events"], "Choose a mapped input and a supported event.")
        event = device["events"][fn]
        result.update(source=source, fn=fn)
    _require(isinstance(event, str) and EVENT.fullmatch(event), "Enter an uppercase event name.")
    return {**result, "event": event}


def validate(raw, devices, scenes, cues):
    _require(isinstance(raw, list) and len(raw) <= 64 and all(isinstance(mode, dict) for mode in raw),
             "Provide up to 64 mode definitions.")
    ids = [_key(mode.get("id")) for mode in raw]
    _require(len(ids) == len(set(ids)), "Mode IDs must be unique.")
    modes = []
    for mode in raw:
        ident = mode["id"]
        name = mode.get("name")
        _require(isinstance(name, str) and 0 < len(name.strip()) <= 80, "Enter a mode name of up to 80 characters.")
        milliseconds = mode.get("durationMs", 0)
        _require(type(milliseconds) is int and 0 <= milliseconds <= 3_600_000, "Set a time limit from zero to 3,600 seconds.")
        starts, steps = mode.get("start"), mode.get("steps")
        _require(isinstance(starts, list) and 1 <= len(starts) <= 24, "Add between 1 and 24 start triggers.")
        _require(isinstance(steps, list) and 1 <= len(steps) <= 40 and all(isinstance(step, dict) for step in steps),
                 "Add between 1 and 40 steps.")
        music = mode.get("music", "")
        _require(music == "" or isinstance(music, str) and cues.get(music) == "music", "Choose a Music cue.")
        completion_scene = mode.get("completionScene", "")
        completion_cue = mode.get("completionCue", "")
        _require(isinstance(completion_scene, str) and (not completion_scene or completion_scene in scenes),
                 "Choose a configured Lighting scene for mode completion.")
        _require(isinstance(completion_cue, str) and (not completion_cue or completion_cue in cues and cues[completion_cue] != "music"),
                 "Choose a mode completion sound outside the Music bus.")
        normalized_steps = []
        earlier = []
        for step in steps:
            step_id = _key(step.get("id"))
            _require(step_id not in earlier, "Step IDs must be unique within each mode.")
            gate = _choice(step.get("gate", "start"), ("start", "previous", "earlier", "any", "all"), "step availability")
            dependencies = _references(step.get("requires", []), earlier, "earlier steps")
            _require(gate == "start" or bool(earlier), "The first step must be available at mode start.")
            _require(gate not in ("any", "all") or bool(dependencies), "Select at least one earlier step.")
            scene, cue = step.get("scene", ""), step.get("cue", "")
            _require(isinstance(scene, str) and (not scene or scene in scenes), "Choose a configured Lighting scene.")
            _require(isinstance(cue, str) and (not cue or cue in cues and cues[cue] != "music"), "Choose a sound cue outside the Music bus.")
            normalized_steps.append({"id": step_id, "trigger": _trigger(step.get("trigger"), devices),
                                     "gate": gate, "requires": dependencies, "scene": scene, "cue": cue})
            earlier.append(step_id)
        finish = mode.get("finish", "")
        _require(finish == "" or finish in earlier, "Choose an existing final step.")
        modes.append({
            "id": ident, "name": name.strip(), "enabled": mode.get("enabled") is not False,
            "durationMs": milliseconds, "music": music, "finish": finish,
            "completionScene": completion_scene,
            **({"completionCue": completion_cue} if "completionCue" in mode else {}),
            "repeat": mode.get("repeat") is True, "carryStart": mode.get("carryStart") is True,
            "requires": _references(mode.get("requires", []), set(ids) - {ident}, "prerequisite modes"),
            "match": _choice(mode.get("match", "all"), ("any", "all", "ordered"), "start matching"),
            "start": [_trigger(row, devices) for row in starts], "steps": normalized_steps,
        })
    dependencies = {mode["id"]: mode["requires"] for mode in modes}
    checked = set()

    def visit(ident, trail):
        _require(ident not in trail, "Missions cannot depend on each other in a circle.")
        if ident not in checked:
            for parent in dependencies[ident]:
                visit(parent, trail | {ident})
            checked.add(ident)

    for ident in dependencies:
        visit(ident, set())
    return modes


def catalog(mapping):
    from pinballctl.runtime.events.ingress import _hardware_event_index, load_registry
    from pinballctl.runtime.rules.runtime import _canonicalize_hardware_trigger_events

    hardware, _ = build_hardware_devices(mapping.get("data", mapping))
    allowed, _ = _hardware_event_index(load_registry())
    result = {}
    for device in hardware:
        if device["deviceClass"] not in allowed:
            continue
        events = {}
        for fn in sorted(allowed[device["deviceClass"]] - {"NFC_MATCHED"}):
            trigger = {"type": "hardware", "source": device["id"], "event": f"{device['eventBase']}_{fn}", "fn": fn}
            _canonicalize_hardware_trigger_events([{"triggers": [trigger]}])
            events[fn] = trigger["event"]
        if events:
            result[device["id"]] = {**device, "events": events}
    return result


def watches(modes):
    triggers = {}
    for mode in modes:
        if not mode["enabled"]:
            continue
        for row in [*mode["start"], *(step["trigger"] for step in mode["steps"])]:
            if row["type"] == "hardware":
                key = (row["source"], row["fn"])
                triggers[key] = {field: row[field] for field in ("type", "source", "event", "fn")}
    return [
        {"id": 1100000 + index, "name": "Mode input observation", "enabled": True,
         "triggers": [trigger], "actions": []}
        for index, trigger in enumerate(triggers.values())
    ]
