"""Inventory saved references without normalizing or rewriting their codes."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode

from flask import current_app

PATHS = {
    "rules": ("rules/rules.json", []),
    "modes": ("modes/modes.json", []),
    "scoring": ("scoring/scoring.json", {}),
    "media": ("media/media.json", {}),
    "audio": ("audio/audio.json", {}),
}
MEDIA_KINDS = ("godot_action", "media_token")
CUSTOM_KINDS = ("event", "flag", "counter", "timer", *MEDIA_KINDS)
EVENT_CODE = re.compile(r"[A-Z0-9_]{1,96}")
LABELS = {
    "rules": "Rules", "modes": "Modes", "scoring": "Scoring", "media": "Media", "audio": "Audio",
}


def title(code):
    return code.replace("_", " ").strip().capitalize() or code


def builtin(kind, code, owner, description, *, prefix, name=None, emit=False):
    # The prefixed token is for display. Saved references and runtime consumers use code.
    token = code.upper()
    if not token.startswith(prefix + "_"):
        token = f"{prefix}_{token}"
    return dict(kind=kind, code=code, token=token, title=name or title(code),
                description=description, owner=owner, origin="system", emit=emit)


def read_json(path, empty):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return empty


def write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def write_json(path, data):
    write_bytes(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def metadata_path(instance):
    return Path(instance) / "rules" / "definitions.json"


def load_documents(instance):
    return {module: read_json(Path(instance) / path, default) for module, (path, default) in PATHS.items()}


def objects(value):
    return (row for row in value if isinstance(row, dict)) if isinstance(value, list) else ()


@dataclass
class Reference:
    module: str
    item: str
    identity: str
    role: str
    kind: str
    target: dict
    field: str
    enabled: bool
    style: str = ""
    section: str = ""
    detail: str = ""

    @property
    def code(self):
        return self.target[self.field]

    def display(self):
        query = {"definitionItem": self.identity}
        if self.section:
            query["definitionSection"] = self.section
        if self.detail:
            query["definitionDetail"] = self.detail
        href = None
        if self.identity and not (self.module == "media" and self.section == "layers" and not self.detail):
            href = f"/{self.module}?{urlencode(query)}"
        return dict(module=LABELS[self.module], item=self.item, role=self.role, enabled=self.enabled,
                    href=href, field=self.style or self.field, itemId=self.identity)


def references(module, document, event_titles=None):
    result = []

    def add(owner, role, kind, row, field, style="", *, name=None, section="", detail=""):
        value = row.get(field)
        if isinstance(value, str) and value.strip():
            identity = str(owner.get("id") or "")
            title_text = str(name or owner.get("name") or identity or "Unnamed entry")
            result.append(Reference(module, title_text, identity, role, kind, row, field,
                                    owner.get("enabled", True) is not False, style, section, detail))

    if module == "rules":
        for rule in objects(document):
            for category in ("trigger", "condition"):
                entries = list(objects(rule.get(category + "s")))
                grouped = rule.get(category + "Groups")
                if isinstance(grouped, dict):
                    for group in objects(grouped.get("groups")):
                        entries.extend(objects(group.get("items")))
                for row in entries:
                    kind = row.get("type")
                    params = row.get("params") if isinstance(row.get("params"), dict) else {}
                    if category == "trigger":
                        if kind in ("custom", "system", "game", "ball"):
                            add(rule, "Listens for", "event", row, "event", kind, section="triggers")
                        elif kind == "timer":
                            add(rule, "Listens for expiry of", "timer", params, "timer", section="triggers")
                    elif kind in ("flag", "counter", "timer"):
                        add(rule, "Checks", kind, row, "key", section="conditions")
                    elif kind == "time_since_event" and params.get("eventType") != "hardware":
                        add(rule, "Checks time since", "event", row, "key", params.get("eventType", "system"),
                            section="conditions")
                    elif (kind, row.get("key")) in (
                        ("game", "status"), ("ball", "confidence"), ("ball", "occupancyConfidence")
                    ):
                        add(rule, "Checks", "game_status" if kind == "game" else "ball_confidence", row, "value", section="conditions")
            for row in objects(rule.get("actions")):
                kind = row.get("type")
                if kind == "emit_event":
                    params = row.get("params") if isinstance(row.get("params"), dict) else {}
                    add(rule, "Emits", "event", row, "target", params.get("eventType", ""), section="actions")
                    if params.get("name"):
                        add(rule, "Emits", "event", params, "name", params.get("eventType", ""), section="actions")
                elif kind in ("set_flag", "set_counter", "inc_counter", "start_timer", "pause_timer",
                              "resume_timer", "reset_timer"):
                    add(rule, "Updates", kind.rsplit("_", 1)[-1], row, "target", section="actions")
    elif module == "modes":
        for mode in objects(document):
            for row in objects(mode.get("start")):
                if row.get("type") in ("system", "custom"):
                    add(mode, "Starts on", "event", row, "event", row["type"], section="start")
            for step in objects(mode.get("steps")):
                row = step.get("trigger")
                if isinstance(row, dict) and row.get("type") in ("system", "custom"):
                    add(mode, "Step listens for", "event", row, "event", row["type"], section="steps",
                        detail=str(step.get("id") or ""))
    elif module == "scoring" and isinstance(document, dict):
        settings = document.get("settings")
        if isinstance(settings, dict):
            owner = {"name": "Scoring settings", "enabled": settings.get("emitEvents", True)}
            for field in ("scoreEvent", "comboEvent", "multiplierEvent"):
                add(owner, "Emits", "event", settings, field, "settings")
        for section, label in (("basePoints", "Base points"), ("scoreRules", "Scoring rule"), ("combos", "Combo")):
            for index, row in enumerate(objects(document.get(section)), start=1):
                event = row.get("eventName")
                name = row.get("name")
                if not name and section == "basePoints" and isinstance(event, str) and event:
                    name = (event_titles or {}).get(event) or title(event)
                name = name or f"{label} {index}"
                matches = objects(row.get("steps")) if section == "combos" else (row,)
                for match in matches:
                    if match.get("mode") == "event" or not (match.get("mode") or match.get("source")):
                        add(row, "Listens for", "event", match, "eventName", section, name=name, section=section)
                add(row, "Emits", "event", row, "emitEvent", section, name=name, section=section)
    elif module == "media" and isinstance(document, dict):
        for scene in objects(document.get("scenes")):
            for layer in (scene, *objects(scene.get("layers"))):
                detail = "" if layer is scene else str(layer.get("id") or "")
                layer_name = layer.get("name") if detail else ""
                name = f"{scene.get('name') or scene.get('id')} · {layer_name}" if layer_name else None
                if layer.get("type") == "text":
                    add(scene, "Displays", "media_token", layer, "valueKey", layer.get("name", "Text layer"), name=name,
                        section="layers", detail=detail)
                for row in objects(layer.get("godotInputMappings")):
                    kind = row.get("triggerType")
                    if kind != "hardware":
                        add(scene, "Listens for", "event", row, "eventName", kind or "custom", name=name,
                            section="layers", detail=detail)
                    if (row.get("inputKind") or ("key" if row.get("key") and not row.get("action") else "action")) == "action":
                        add(scene, "Invokes", "godot_action", row, "inputValue" if "inputValue" in row else "action",
                            name=name, section="layers", detail=detail)
    elif module == "audio" and isinstance(document, dict):
        for row in objects(document.get("mappings")):
            if str(row.get("matchMode") or "exact") == "exact":
                event = str(row.get("eventName") or "")
                add(row, "Listens for", "event", row, "eventName",
                    name=row.get("name") or (event_titles or {}).get(event) or title(event), section="events")
    return result


def system_entries(instance, documents):
    output = {}
    for provider in current_app.extensions.get("definition_providers", ()):
        for entry in provider(instance, documents):
            output[(entry["kind"], entry["code"])] = entry
    return output


def state_details(instance):
    from pinballctl.runtime.rules.evaluation import state_transaction

    with state_transaction(instance) as state:
        configs = {kind: dict(rows) for kind, rows in state.get("definitions", {}).items()}
        labels = state.get("stateLabels", {})
        for kind in ("flag", "counter"):
            for key in state[kind + "s"]:
                configs.setdefault(kind, {}).setdefault(key, {"scope": "global"})
    return configs, labels


def inventory(instance, documents=None):
    documents = load_documents(instance) if documents is None else documents
    current = system_entries(instance, documents)
    metadata = read_json(metadata_path(instance), {})
    configs, labels = state_details(instance)
    event_titles = {code: row.get("title") for code, row in metadata.get("event", {}).items()}
    event_titles.update({code: row["title"] for (kind, code), row in current.items() if kind == "event"})
    refs = defaultdict(list)
    for module, document in documents.items():
        for ref in references(module, document, event_titles):
            refs[ref.kind, ref.code].append(ref)
    keys = current.keys() | refs.keys()
    for source in (metadata, configs):
        keys |= {(kind, code) for kind in CUSTOM_KINDS for code in source.get(kind, {})}
    entries = {}
    for kind, code in sorted(keys):
        key = kind, code
        config = configs.get(kind, {}).get(code, {})
        custom = metadata.get(kind, {}).get(code)
        row = current.get(key) or dict(
            kind=kind, code=code, origin="custom", owner="", emit=kind == "event",
            title=(custom or {}).get("title") or labels.get(kind, {}).get(code) or title(code),
            description=(custom or {}).get("description", ""),
            external=bool((custom or {}).get("external")),
            discovered=custom is None,
        )
        entries[key] = {**row, "config": config, "uses": [ref.display() for ref in refs[key]]}
    return entries, refs


def selectable(entry, reference):
    if not entry:
        return False
    if reference.role == "Emits":
        if reference.module == "scoring" and reference.style == "settings" and entry["owner"] == "Scoring":
            return entry["code"] == {
                "scoreEvent": "SCORE_CHANGED",
                "comboEvent": "SCORE_COMBO_HIT",
                "multiplierEvent": "SCORE_MULTIPLIER_CHANGED",
            }.get(reference.field)
        if not entry["emit"]:
            return False
        if reference.module == "rules" and reference.style in ("custom", "system"):
            return (entry["origin"] == "custom") == (reference.style == "custom")
        return entry["origin"] == "custom"
    if reference.module == "rules" and reference.style == "custom" and reference.role == "Listens for":
        return entry["owner"] not in ("Game Management", "Ball Management")
    if reference.kind in ("game_status", "ball_confidence"):
        return entry["origin"] == "system"
    if reference.kind == "event" and reference.style in ("system", "game", "ball"):
        return entry["origin"] == "system"
    if reference.kind == "timer":
        return bool(entry.get("config"))
    return True


def validate_changes(instance, module, before, after):
    """Accept legacy references in place and require defined choices for new ones."""
    if before == after:
        return
    def key(ref):
        return ref.identity or ref.item, ref.kind, ref.role, ref.style, ref.code

    previous = Counter(map(key, references(module, before)))
    documents = load_documents(instance)
    entries, _ = inventory(instance, documents)
    if module == "modes":
        documents["modes"] = after
        entries.update(system_entries(instance, documents))
    for ref in references(module, after):
        identity = key(ref)
        if previous[identity]:
            previous[identity] -= 1
        elif not selectable(entries.get((ref.kind, ref.code)), ref):
            raise ValueError(f"{ref.item}: choose a valid {ref.kind.replace('_', ' ')} in Definitions ({ref.code}).")
