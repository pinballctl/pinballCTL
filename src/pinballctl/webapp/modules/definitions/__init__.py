"""Shared gameplay definitions and reference management."""

from flask import Blueprint

MODULE_META = {"title": "Definitions", "order": 11, "icon": "tag", "category": "authoring"}
bp = Blueprint("definitions", __name__, template_folder="templates", static_folder="static")
api_bp = Blueprint("definitions_api", __name__)

from . import api, views
