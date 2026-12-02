"""Gameplay Modes authoring interface."""

from flask import Blueprint

bp = Blueprint("modes", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("modes_api", __name__)
MODULE_META = {"title": "Modes", "order": 10, "icon": "list-check", "category": "authoring"}

from . import api, views


def definition_entries(instance, documents):
    from pinballctl.runtime.modes.config import event_name
    from ..definitions.catalog import builtin, objects

    for mode in objects(documents["modes"]):
        if not mode.get("id"):
            continue
        name = mode.get("name") or mode["id"]
        for result, suffix, detail in (
            ("STARTED", "started", "The mode begins."),
            ("STEP_COMPLETED", "step completed", "A step in the mode is completed."),
            ("COMPLETED", "completed", "The final step in the mode is completed."),
            ("ENDED", "ended", "The mode ends and reports the reason."),
        ):
            yield builtin("event", event_name(mode["id"], result), "Modes", detail,
                          prefix="MODE", name=f"{name} {suffix}")
