"""Scoring module UI and API wiring."""

from flask import Blueprint

bp = Blueprint("scoring", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("scoring_api", __name__)

MODULE_META = {
    "title": "Scoring",
    "order": 11,
    "icon": "calculator",
    "category": "authoring",
}

from . import views, api  # noqa


def definition_entries(instance, documents):
    from ..definitions.catalog import builtin

    yield builtin("event", "SCORE_CHANGED", "Scoring", "A player's score has changed.", prefix="SCORE")
    yield builtin("event", "SCORE_COMBO_HIT", "Scoring", "A configured scoring combo is completed.", prefix="SCORE")
    yield builtin("event", "SCORE_MULTIPLIER_CHANGED", "Scoring", "The current scoring multiplier changes.", prefix="SCORE")
