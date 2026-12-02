from flask import Blueprint

bp = Blueprint("game", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("game_api", __name__)
MODULE_META = {
    "title": "Game Management",
    "order": 9,
    "icon": "play",
    "category": "authoring",
}
from . import api, views


def definition_entries(instance, documents):
    from pinballctl.runtime.game.registry import GAME_EVENTS
    from ..definitions.catalog import builtin, title

    statuses = {
        "IDLE": ("Idle", "No game is running."),
        "START_REQUESTED": ("Start requested", "A request to start a game is being processed."),
        "PREPARING": ("Waiting for launch", "The current turn is waiting for a ball to launch."),
        "BALL_ACTIVE": ("Ball in play", "The current turn has a ball in play."),
        "TURN_END_PENDING": ("Turn end pending", "The current turn is waiting to finish."),
        "PAUSED": ("Paused", "The game is paused."),
        "RECOVERY_REQUIRED": ("Recovery required", "The game is waiting for recovery."),
        "GAME_ENDED": ("Game ended", "The last game has ended."),
        "FAULT": ("Fault", "A game fault has stopped play."),
    }
    for code, (name, description) in statuses.items():
        yield builtin("game_status", code, "Game Management", description, prefix="GAME", name=name)
    for code in GAME_EVENTS:
        yield builtin("event", code, "Game Management", f"Game Management reports: {title(code)}.", prefix="GAME")
