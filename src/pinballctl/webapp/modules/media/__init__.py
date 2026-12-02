"""Media module wiring and menu metadata."""

from flask import Blueprint

bp = Blueprint("media", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("media_api", __name__)

MODULE_META = {
    "title": "Media",
    "order": 14,
    "icon": "film",
    "category": "authoring",
}

from . import views, api  # noqa


def definition_entries(instance, documents):
    from pinballctl.runtime.media.godot_runtime import _default_overlay_values
    from ..definitions.catalog import builtin

    descriptions = {
        "player": "The current player number.",
        "score": "The current player's score.",
        "ball": "The current ball number.",
        "credit": "The number of credits available.",
        "game_elapsed_time": "The elapsed time in the current game.",
    }
    for code in _default_overlay_values():
        yield builtin("media_token", code, "Media", descriptions.get(code, "A live game text value."),
                      prefix="MEDIA")
    for code, description in {
        "MEDIA_SCENE_PLAY": "Requests playback of a Media scene.",
        "MEDIA_SCENE_STOP": "Requests that a Media scene stop.",
        "MEDIA_SCENE_COMPLETE": "Reports that a Media scene completed.",
    }.items():
        yield builtin("event", code, "Media", description, prefix="MEDIA", emit=code != "MEDIA_SCENE_COMPLETE")
    for action in ("accept", "cancel", "left", "right", "up", "down", "focus_next", "focus_prev"):
        label = action.replace("_", " ")
        yield builtin("godot_action", f"ui_{action}", "Godot", f"Godot's built-in UI {label} action.",
                      prefix="GODOT", name=f"UI {label}")
