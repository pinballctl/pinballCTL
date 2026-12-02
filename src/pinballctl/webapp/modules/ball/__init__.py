from flask import Blueprint

bp = Blueprint("ball", __name__)
api_bp = Blueprint("ball_api", __name__)
MODULE_META = {
    "title": "Ball Management",
    "order": 10,
    "icon": "circle",
    "category": "authoring",
}
from . import views
from ..game.api import install_api

install_api(api_bp, "ball")


def definition_entries(instance, documents):
    from pinballctl.runtime.game.registry import BALL_EVENTS
    from ..definitions.catalog import builtin, title

    for code, description in {
        "confirmed": "Sensors confirm the ball observation.",
        "inferred": "The ball observation is inferred from available evidence.",
        "unknown": "There is insufficient evidence for a ball observation.",
    }.items():
        yield builtin("ball_confidence", code, "Ball Management", description, prefix="BALL")
    for code in BALL_EVENTS:
        description = ("Ball Management confirmed a ball launch." if code == "BALL_LAUNCHED"
                       else f"Ball Management reports: {title(code)}.")
        yield builtin("event", code, "Ball Management", description, prefix="BALL")
