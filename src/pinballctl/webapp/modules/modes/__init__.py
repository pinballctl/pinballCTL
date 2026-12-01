"""Gameplay Modes authoring interface."""

from flask import Blueprint

bp = Blueprint("modes", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("modes_api", __name__)
MODULE_META = {"title": "Modes", "order": 10, "icon": "list-check", "category": "authoring"}

from . import api, views
