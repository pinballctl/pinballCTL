"""Definitions migration and reference protection through the authoring API."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from flask import Flask

from pinballctl.webapp.modules import ball, definitions, game, media, modes, rules, scoring
from pinballctl.webapp.modules.definitions import catalog


class DefinitionsTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        app = Flask(__name__, instance_path=folder.name)
        app.extensions["definition_providers"] = [
            module.definition_entries for module in (ball, game, media, modes, rules, scoring)
        ]
        for module in (definitions, scoring, media):
            app.register_blueprint(module.api_bp, url_prefix=f"/api/{module.__name__.split('.')[-1]}")
        self.client = app.test_client()
        self.app = app

    def write(self, module, document):
        path = self.root / catalog.PATHS[module][0]
        catalog.write_json(path, document)
        return path

    def register(self, code, title=None):
        return self.client.put(f"/api/definitions/event/{code}", json={"title": title or code})

    def test_discovery_leaves_disabled_rules_and_spelling_intact(self):
        path = self.write("rules", [{
            "id": "jackpot", "name": "Collect jackpot", "enabled": False,
            "actions": [{"type": "emit_event", "target": "JACKPOT_COLLECTED"}],
        }])
        self.write("scoring", {"basePoints": [
            {"id": "award", "mode": "event", "eventName": "JACKPOT_COLECTED", "points": 50},
        ]})
        before = path.read_bytes()
        result = self.client.get("/api/definitions/").json
        entries = {(row["kind"], row["code"]): row for row in result["definitions"]}
        self.assertEqual(entries["game_status", "BALL_ACTIVE"]["title"], "Ball in play")
        self.assertEqual(entries["event", "BALL_LAUNCHED"]["origin"], "system")
        self.assertTrue(entries["event", "JACKPOT_COLLECTED"]["discovered"])
        self.assertFalse(entries["event", "JACKPOT_COLLECTED"]["uses"][0]["enabled"])
        self.assertEqual(entries["event", "JACKPOT_COLECTED"]["uses"][0]["role"], "Listens for")
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(self.client.delete("/api/definitions/event/BALL_LAUNCHED").status_code, 409)
        self.assertEqual(self.client.delete("/api/definitions/event/JACKPOT_COLLECTED").status_code, 409)

    def test_system_tokens_are_prefixed_by_owner_and_keep_runtime_codes(self):
        self.write("modes", [{"id": "ramp_run", "name": "Ramp run"}])
        data = self.client.get("/api/definitions/").json["definitions"]
        system = {(row["kind"], row["code"]): row["token"] for row in data if row["origin"] == "system"}
        for key, token in {
            ("game_status", "IDLE"): "GAME_IDLE",
            ("game_status", "BALL_ACTIVE"): "GAME_BALL_ACTIVE",
            ("event", "PLAYER_CHANGED"): "GAME_PLAYER_CHANGED",
            ("event", "GAME_STARTED"): "GAME_STARTED",
            ("event", "BALL_LAUNCHED"): "BALL_LAUNCHED",
            ("event", "BOOT_COMPLETED"): "SYSTEM_BOOT_COMPLETED",
            ("flag", "IDLE"): "SYSTEM_IDLE",
            ("event", "CONFIG_SYNCED"): "BRIDGE_CONFIG_SYNCED",
            ("event", "WATCHDOG_TRIGGERED"): "FAULT_WATCHDOG_TRIGGERED",
            ("event", "RULE_TIMER_EXPIRED"): "RULE_TIMER_EXPIRED",
            ("event", "MODE_RESULT_RAMP_RUN_COMPLETED"): "MODE_RESULT_RAMP_RUN_COMPLETED",
            ("event", "SCORE_CHANGED"): "SCORE_CHANGED",
            ("media_token", "score"): "MEDIA_SCORE",
            ("godot_action", "ui_accept"): "GODOT_UI_ACCEPT",
        }.items():
            with self.subTest(key=key):
                self.assertEqual(system[key], token)

    def test_usage_links_target_the_editor_section_and_name_unnamed_awards(self):
        event = "MODE_RESULT_RAMP_RUN_COMPLETED"
        self.write("modes", [{"id": "ramp_run", "name": "Ramp run", "steps": [
            {"id": "finish", "trigger": {"type": "custom", "event": event}},
        ]}])
        self.write("scoring", {"basePoints": [{"id": "award", "eventName": event, "mode": "event"}]})
        self.write("rules", [{"id": "watch", "name": "Watch mode", "triggers": [
            {"type": "custom", "event": event},
        ]}])
        self.write("media", {"scenes": [{"id": "display", "name": "Backglass", "layers": [
            {"id": "intro", "type": "godot_scene", "name": "Intro", "godotInputMappings": [
                {"triggerType": "custom", "eventName": event, "action": "ui_accept"},
            ]},
        ]}]})
        self.write("audio", {"mappings": [{"id": "celebrate", "eventName": event}]})
        entries = self.client.get("/api/definitions/").json["definitions"]
        entry = next(row for row in entries if row["kind"] == "event" and row["code"] == event)
        uses = {row["module"]: row for row in entry["uses"]}
        self.assertEqual(uses["Scoring"]["item"], "Ramp run completed")
        for module, href in {
            "Scoring": "/scoring?definitionItem=award&definitionSection=basePoints",
            "Rules": "/rules?definitionItem=watch&definitionSection=triggers",
            "Modes": "/modes?definitionItem=ramp_run&definitionSection=steps&definitionDetail=finish",
            "Media": "/media?definitionItem=display&definitionSection=layers&definitionDetail=intro",
            "Audio": "/audio?definitionItem=celebrate&definitionSection=events",
        }.items():
            with self.subTest(module=module):
                self.assertEqual(uses[module]["href"], href)

    def test_ball_tokens_keep_the_saved_confidence_values(self):
        path = self.write("rules", [{
            "id": "observe", "name": "Observe ball", "conditions": [
                {"type": "ball", "key": "confidence", "op": "==", "value": "confirmed"},
            ],
        }])
        before = path.read_bytes()
        result = self.client.get("/api/definitions/").json
        confidence = {row["code"]: row for row in result["definitions"] if row["kind"] == "ball_confidence"}
        self.assertEqual({code: row["token"] for code, row in confidence.items()}, {
            "confirmed": "BALL_CONFIRMED", "inferred": "BALL_INFERRED", "unknown": "BALL_UNKNOWN",
        })
        self.assertEqual(confidence["confirmed"]["uses"][0]["item"], "Observe ball")
        self.assertEqual(path.read_bytes(), before)

    def test_preview_is_required_and_stale_previews_fail(self):
        self.assertEqual(self.register("GOOD_EVENT").status_code, 200)
        path = self.write("scoring", {"basePoints": [{"id": "a", "mode": "event", "eventName": "TYPO"}]})
        change = {"kind": "event", "code": "TYPO", "replacement": "GOOD_EVENT"}
        before = path.read_bytes()
        preview = self.client.post("/api/definitions/replace", json=change).json
        self.assertEqual(path.read_bytes(), before)
        document = catalog.read_json(path, {})
        document["basePoints"][0]["points"] = 10
        self.write("scoring", document)
        response = self.client.post("/api/definitions/replace", json={
            **change, "revision": preview["revision"], "confirm": True,
        })
        self.assertEqual(response.status_code, 409)
        preview = self.client.post("/api/definitions/replace", json=change).json
        response = self.client.post("/api/definitions/replace", json={
            **change, "revision": preview["revision"], "confirm": True,
        })
        self.assertEqual(response.status_code, 200, response.json)
        self.assertEqual(catalog.read_json(path, {})["basePoints"][0]["eventName"], "GOOD_EVENT")
        self.assertEqual(self.client.delete("/api/definitions/event/GOOD_EVENT").status_code, 409)

    def test_new_scoring_references_require_definition_and_existing_ones_can_be_edited(self):
        self.write("scoring", {"basePoints": [
            {"id": "existing", "mode": "event", "eventName": "OLD", "points": 50},
        ]})
        response = self.client.get("/api/scoring/config")
        config = response.json["config"]
        config["basePoints"][0]["points"] = 99
        response = self.client.post("/api/scoring/config", json={"config": config})
        self.assertEqual(response.status_code, 200, response.json)
        config["basePoints"][0]["eventName"] = "NEW"
        self.assertEqual(self.client.post("/api/scoring/config", json={"config": config}).status_code, 400)
        self.assertEqual(self.register("NEW").status_code, 200)
        self.assertEqual(self.client.post("/api/scoring/config", json={"config": config}).status_code, 200)
        self.assertEqual(self.client.delete("/api/definitions/event/NEW").status_code, 409)

    def test_concurrent_delete_and_save_cannot_leave_a_dangling_reference(self):
        self.assertEqual(self.register("RACING_EVENT").status_code, 200)
        config = self.client.get("/api/scoring/config").json["config"]
        config["basePoints"] = [{"id": "one", "mode": "event", "eventName": "RACING_EVENT", "points": 10}]
        with ThreadPoolExecutor(max_workers=2) as executor:
            save = executor.submit(self.app.test_client().post, "/api/scoring/config", json={"config": config})
            delete = executor.submit(self.app.test_client().delete, "/api/definitions/event/RACING_EVENT")
            status = save.result().status_code, delete.result().status_code
        self.assertIn(status, {(200, 409), (400, 200)})

    def test_older_metadata_only_loads_supported_definition_kinds(self):
        catalog.write_json(catalog.metadata_path(self.root), {
            "event": {"JACKPOT_HIT": {"title": "Jackpot hit"}},
            "_reviews": {"event:JACKPOT_HIT": {"code": "JACKPOT_HIT"}},
        })
        rows = self.client.get("/api/definitions/").json["definitions"]
        self.assertFalse(any(row["kind"] == "_reviews" for row in rows))
        self.assertTrue(any(row["code"] == "JACKPOT_HIT" and row["title"] == "Jackpot hit" for row in rows))

    def test_unreferenced_timer_can_be_deleted(self):
        uri = "/api/definitions/timer/COUNTDOWN"
        response = self.client.put(uri, json={"title": "Countdown", "scope": "global",
                                             "clock": "wall", "durationMs": 2000})
        self.assertEqual(response.status_code, 200, response.json)
        self.assertEqual(self.client.delete(uri).status_code, 200)
        rows = self.client.get("/api/definitions/").json["definitions"]
        self.assertFalse(any(row["code"] == "COUNTDOWN" for row in rows))
