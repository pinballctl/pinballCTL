"""Shared catalog, definition edits and reviewed reference replacements."""

from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from flask import current_app, jsonify, request

from pinballctl.runtime.backup.guard import access
from pinballctl.runtime.rules import scoped_state
from pinballctl.runtime.rules.evaluation import state_transaction

from . import api_bp, catalog


@contextmanager
def authoring():
    from ..rules.wizards.api import rules_lock

    with access(current_app.instance_path), rules_lock():
        yield


def idle(instance):
    from pinballctl.runtime.game import runtime, store

    with store.transaction(instance, write=False) as database:
        return store.read(database, "game", runtime.initial())["status"] in ("IDLE", "GAME_ENDED")


@api_bp.get("/")
def list_definitions():
    instance = current_app.instance_path
    with authoring():
        entries, _ = catalog.inventory(instance)
        return jsonify(ok=True, definitions=list(entries.values()))


@api_bp.put("/<kind>/<path:code>")
def save_definition(kind, code):
    instance = current_app.instance_path
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or kind not in catalog.CUSTOM_KINDS:
        return jsonify(ok=False, error="Choose a custom definition type."), 400
    if not isinstance(body.get("title"), str) or not body["title"].strip() or len(body["title"]) > 120:
        return jsonify(ok=False, error="Enter a title of up to 120 characters."), 400
    description = body.get("description", "")
    if not isinstance(description, str) or len(description) > 1000:
        return jsonify(ok=False, error="Enter a description of up to 1,000 characters."), 400
    with authoring():
        entries, _ = catalog.inventory(instance)
        existing = entries.get((kind, code), {})
        if existing.get("origin") == "system":
            return jsonify(ok=False, error="System definitions are read-only."), 409
        if not existing and kind == "event" and not catalog.EVENT_CODE.fullmatch(code):
            return jsonify(ok=False, error="Use 1–96 uppercase letters, digits or underscores."), 400
        if kind == "event":
            from pinballctl.runtime.game.registry import RESERVED
            from pinballctl.runtime.modes.config import RESULT_PREFIX
            if code.upper() in RESERVED or code.upper().startswith(RESULT_PREFIX):
                return jsonify(ok=False, error="This event code is reserved."), 400
        if kind in catalog.MEDIA_KINDS and (len(code) > 96 or not code.strip()):
            return jsonify(ok=False, error="Enter a media identifier of up to 96 characters."), 400
        path = catalog.metadata_path(instance)
        metadata = catalog.read_json(path, {})
        edit = {"title": body["title"].strip(), "description": description.strip()}
        if kind in ("event", *catalog.MEDIA_KINDS):
            edit["external"] = bool(body.get("external"))
        metadata.setdefault(kind, {})[code] = edit
        if kind in scoped_state.KINDS:
            current_config = existing.get("config", {})
            try:
                config = scoped_state.definition(kind, code, body) if (
                    "scope" in body and any(body.get(key) != current_config.get(key)
                                            for key in ("scope", "clock", "durationMs"))
                ) else current_config
            except ValueError as error:
                return jsonify(ok=False, error=str(error)), 400
            if config != current_config or not existing:
                if not config:
                    return jsonify(ok=False, error="Choose a scope for the definition."), 400
                if not idle(instance):
                    return jsonify(ok=False, error="End the game before changing state configuration."), 409
                with state_transaction(instance) as state:
                    scoped_state.set_definition(state, kind, code, config)
                    catalog.write_json(path, metadata)
                return jsonify(ok=True)
        catalog.write_json(path, metadata)
        return jsonify(ok=True)


@api_bp.delete("/<kind>/<path:code>")
def delete_definition(kind, code):
    instance = current_app.instance_path
    with authoring():
        entries, refs = catalog.inventory(instance)
        entry = entries.get((kind, code))
        if not entry:
            return jsonify(ok=False, error="Definition not found."), 404
        if entry["origin"] == "system" or refs[kind, code] or entry.get("external"):
            return jsonify(ok=False, error="This definition is built in or still in use.", uses=entry["uses"]), 409
        path = catalog.metadata_path(instance)
        metadata = catalog.read_json(path, {})
        metadata.get(kind, {}).pop(code, None)
        if kind in scoped_state.KINDS:
            if not idle(instance):
                return jsonify(ok=False, error="End the game before removing state definitions."), 409
            with state_transaction(instance) as state:
                state.get("definitions", {}).get(kind, {}).pop(code, None)
                state.get("stateLabels", {}).get(kind, {}).pop(code, None)
                state.get(kind + "s", {}).pop(code, None)
                scoped = state.get("scoped", {})
                scoped.get(kind + "s", {}).pop(code, None)
                for values in scoped.get("players", {}).values():
                    values.get(kind + "s", {}).pop(code, None)
                if kind == "timer":
                    state["timerOutbox"] = [row for row in state.get("timerOutbox", []) if row["timer"] != code]
                catalog.write_json(path, metadata)
        else:
            catalog.write_json(path, metadata)
        return jsonify(ok=True)


@api_bp.post("/replace")
def replace_references():
    from ..rules import api as rules_api
    from ..rules.wizards.api import save_atomically
    from ..modes.api import _mode_catalog
    from pinballctl.runtime.game.runtime import observation_rules
    from pinballctl.runtime.modes import config as modes_config

    body = request.get_json(silent=True)
    if not isinstance(body, dict) or any(not isinstance(body.get(key), str) for key in ("kind", "code", "replacement")):
        return jsonify(ok=False, error="Choose a definition and replacement."), 400
    kind, code, replacement = (body[key] for key in ("kind", "code", "replacement"))
    instance = current_app.instance_path
    with authoring():
        documents = catalog.load_documents(instance)
        entries, all_refs = catalog.inventory(instance, documents)
        source = entries.get((kind, code))
        target = entries.get((kind, replacement))
        refs = all_refs[kind, code]
        if not source or source["origin"] == "system" or not refs or code == replacement or not all(
            catalog.selectable(target, ref) for ref in refs
        ):
            return jsonify(ok=False, error="Choose a replacement valid for every reference."), 400
        modules = {ref.module for ref in refs}
        revision = hashlib.sha256(json.dumps(
            [kind, code, replacement, {module: documents[module] for module in sorted(modules)}],
            sort_keys=True, ensure_ascii=False,
        ).encode()).hexdigest()
        uses = [ref.display() for ref in refs]
        if not body.get("confirm"):
            return jsonify(ok=True, revision=revision, uses=uses)
        if body.get("revision") != revision:
            return jsonify(ok=False, error="Configuration changed. Preview the replacement again."), 409
        if not idle(instance):
            return jsonify(ok=False, error="End the game before replacing references."), 409
        for ref in refs:
            ref.target[ref.field] = replacement
        if "rules" in modules:
            issues = rules_api._validate_rules_before_save(rules_api._normalize_rules(deepcopy(documents["rules"])))
            if issues:
                return jsonify(ok=False, error="Rules validation failed.", issues=issues), 400
        if "modes" in modules:
            devices, scenes, cues = _mode_catalog(instance)
            try:
                modes = modes_config.validate(documents["modes"], devices, {row["id"] for row in scenes},
                                             {row["id"]: row["bus"] for row in cues})
                from pinballctl.runtime.ops.rules_blob import build_rules_pd_bytes
                watches = observation_rules(instance, modes=modes)
                if "rules" not in modules and rules_api._rules_path().exists():
                    build_rules_pd_bytes(rules_api._rules_path(), extra_rules=watches)
            except (KeyError, TypeError, ValueError) as error:
                return jsonify(ok=False, error=str(error)), 400
        previous = {}
        try:
            for module in sorted(modules - {"rules"}):
                path = Path(instance) / catalog.PATHS[module][0]
                previous[path] = path.read_bytes()
                catalog.write_json(path, documents[module])
            if "rules" in modules or "modes" in modules:
                save_atomically(documents["rules"])
        except Exception:
            for path, document in previous.items():
                catalog.write_bytes(path, document)
            current_app.logger.exception("Could not replace definition references")
            return jsonify(ok=False, error="Could not save the replacement."), 500
        return jsonify(ok=True, uses=uses, syncRequired=bool(modules & {"rules", "modes"}))
