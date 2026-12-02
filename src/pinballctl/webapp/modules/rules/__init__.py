"""Blueprints for authoring and persisting gameplay rules."""

from flask import Blueprint

MODULE_META = {
    "title": "Rules",
    "order": 10,
    "icon": "toolbox",
}

bp = Blueprint("rules", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("rules_api", __name__)

from . import views, api  # noqa
from .wizards import api as wizard_api  # noqa


def definition_entries(instance, documents):
    from pinballctl.runtime.game.registry import RESERVED, TIMER_EVENT
    from pinballctl.runtime.rules.scoped_state import SYSTEM_FLAGS
    from ..definitions.catalog import builtin, title

    registry = api._load_registry()
    prefixes = {"modes": "MODE", "bridge": "BRIDGE", "faults": "FAULT"}
    for key, category in registry["triggers"]["system"]["categories"].items():
        owner = category["label"]
        for code in category["events"]:
            if isinstance(code, str) and code not in RESERVED:
                yield builtin("event", code, owner, f"{owner} event: {title(code)}.",
                              prefix=prefixes.get(key, "SYSTEM"), emit=True)
    for code in SYSTEM_FLAGS:
        yield builtin("flag", code, "Rules", f"Built-in Rules flag: {title(code)}.", prefix="SYSTEM")
    yield builtin("event", TIMER_EVENT, "Rules", "A configured Rules timer expires.", prefix="RULE")
