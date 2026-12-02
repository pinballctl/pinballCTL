import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4

from pinballctl.runtime.game import runtime as game, store
from pinballctl.runtime.modes import config, runtime
from pinballctl.runtime.rules import play_clock
from pinballctl.runtime.scoring.runtime import save_scoring_config


def event(name, hits=1):
    return {"type": "custom", "event": name, "hits": hits}


def step(ident, trigger, **fields):
    return {"id": ident, "trigger": event(trigger), **fields}


def mode(ident, start, steps, **fields):
    return {"id": ident, "name": ident, "start": start, "steps": steps, **fields}


class ModesTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.instance = Path(directory.name)
        self.clock = 50_000
        clock_patch = patch.object(play_clock, "now_ms", side_effect=lambda: self.clock)
        clock_patch.start()
        self.addCleanup(clock_patch.stop)
        game.configure(self.instance, "game", {"freePlay": True, "ballsPerPlayer": 3})
        game.configure(self.instance, "ball", {"inventory": 2, "sensors": [
            {"source": "launch", "role": "launch", "debounceMs": 0},
            {"source": "drain", "role": "drain", "debounceMs": 0},
        ]})

    def define(self, rows):
        scenes = {"left", "right", "celebrate"}
        cues = {"hit": "sfx", "final_hit": "sfx", "win": "sfx", "music": "music"}
        config.write(self.instance, config.validate(rows, {}, scenes, cues))

    def mode_results(self, identifier, kind):
        with store.transaction(self.instance, write=False) as db:
            name = config.event_name(identifier, kind)
            return [json.loads(row[0]) for row in db.execute("SELECT params FROM outbox WHERE name=? ORDER BY seq", (name,))]


    def command(self, name, authority="operator", **fields):
        self.assertTrue(game.execute(self.instance, name, fields, uuid4().hex, authority=authority)["ok"])

    def sensor(self, name):
        for active in (True, False):
            self.command("OBSERVE", "hardware", sensor=name, active=active)

    def emit(self, name, ident=None, turn=None):
        game.ingest(self.instance, name, "pi.test", {"_turnId": turn or game.read_rules_game(self.instance)["turnId"]},
                    event_id=ident or uuid4().hex)

    def snapshot(self):
        with store.transaction(self.instance, write=False) as db:
            return runtime.progress(db, store.read(db, "game", game.initial())), store.read(db, "scores", {})

    def test_ordered_mode_awards_once_and_unlocks_only_original_player(self):
        completed = config.event_name("ramp_run", "COMPLETED")
        self.define([
            mode("ramp_run", [event("RAMP", 2), event("LANE")], [step("orbit", "ORBIT")], match="ordered"),
            mode("follow_up", [event("START_FOLLOW_UP")], [step("finish", "FINISH")], requires=["ramp_run"]),
        ])
        save_scoring_config(self.instance, {"basePoints": [{"mode": "event", "eventName": completed, "points": 50000}]})
        self.command("REQUEST_START_GAME")
        self.command("REQUEST_ADD_PLAYER")
        self.sensor("launch")
        self.emit("LANE")
        self.emit("RAMP", "ramp-edge")
        self.emit("RAMP", "ramp-edge")
        self.emit("LANE")
        self.assertIsNone(self.snapshot()[0]["active"])
        self.emit("RAMP")
        self.emit("LANE")
        self.assertEqual(self.snapshot()[0]["active"]["id"], "ramp_run")
        first_turn = game.read_rules_game(self.instance)["turnId"]
        self.emit("ORBIT")
        self.emit("ORBIT")
        self.assertEqual(self.snapshot()[1]["1"]["score"], 50000)
        self.sensor("drain")
        self.sensor("launch")
        self.emit("START_FOLLOW_UP", turn=first_turn)
        self.emit("START_FOLLOW_UP")
        self.assertIsNone(self.snapshot()[0]["active"])
        self.sensor("drain")
        self.sensor("launch")
        self.emit("START_FOLLOW_UP")
        self.assertEqual(self.snapshot()[0]["active"]["id"], "follow_up")
        self.sensor("drain")
        self.command("REQUEST_END_GAME")
        self.command("REQUEST_START_GAME")
        self.sensor("launch")
        self.emit("START_FOLLOW_UP")
        self.assertIsNone(self.snapshot()[0]["active"])

    def test_parallel_steps_then_final_with_immediate_chain_and_timeout(self):
        completed = config.event_name("target_chase", "COMPLETED")
        self.define([
            mode("target_chase", [event("START")], [
                step("left", "LEFT", scene="left"), step("right", "RIGHT", scene="right"),
                step("orbit", "ORBIT", gate="all", requires=["left", "right"]),
            ], finish="orbit"),
            mode("timed", [event(completed)], [step("finish", "FINISH")], requires=["target_chase"], durationMs=1000),
        ])
        self.command("REQUEST_START_GAME")
        self.sensor("launch")
        self.emit("START")
        self.emit("ORBIT")
        self.emit("RIGHT")
        self.emit("RIGHT")
        self.assertEqual(self.snapshot()[0]["active"]["completed"], ["right"])
        self.emit("LEFT")
        self.emit("ORBIT")
        self.assertEqual(self.snapshot()[0]["active"]["id"], "timed")
        self.clock += 1000
        runtime.tick(self.instance)
        self.assertIsNone(self.snapshot()[0]["active"])
        self.assertEqual(list(self.snapshot()[0]["players"].values())[0]["completed"], ["target_chase"])

    def test_reject_cycle_and_empty_step_dependencies(self):
        row = mode("first", [event("START")], [step("hit", "HIT")], requires=["second"])
        with self.assertRaisesRegex(ValueError, "circle"):
            self.define([row, mode("second", [event("START")], [step("hit", "HIT")], requires=["first"])])
        with self.assertRaisesRegex(ValueError, "mode start"):
            self.define([mode("first", [event("START")], [step("hit", "HIT", gate="all")])])

    def test_saved_ball_keeps_attempt_and_game_end_clears_it(self):
        game.configure(self.instance, "game", {"ballSaveMs": 10000})
        self.define([mode("target_chase", [event("BALL_LAUNCHED")], [step("finish", "HIT")], durationMs=5000)])
        self.command("REQUEST_START_GAME")
        self.sensor("launch")
        attempt = self.snapshot()[0]["active"]
        self.assertIsNotNone(attempt)
        self.clock += 4000
        self.sensor("drain")
        self.assertEqual(self.snapshot()[0]["active"]["turnId"], attempt["turnId"])
        self.clock += 6000
        runtime.tick(self.instance)
        self.assertIsNotNone(self.snapshot()[0]["active"])
        self.sensor("launch")
        self.clock += 1000
        runtime.tick(self.instance)
        self.assertIsNone(self.snapshot()[0]["active"])

    def test_physical_finishing_hit_scores_before_drain(self):
        source = "ESP32__MAIN__GPIO__10"
        devices = config.catalog({"data": {source: {"function": "Switch", "friendly": "Drain"}}})
        end = {"type": "hardware", "source": source, "fn": "CLOSED"}
        rows = [mode("last_shot", [event("START")], [{"id": "drain", "trigger": end}])]
        definition = config.validate(rows, devices, {}, {})
        config.write(self.instance, definition)
        self.assertEqual(config.watches(definition)[0]["actions"], [])
        game.configure(self.instance, "ball", {"inventory": 2, "sensors": [
            {"source": "launch", "role": "launch", "debounceMs": 0},
            {"source": source, "role": "drain", "debounceMs": 0},
        ]})
        save_scoring_config(self.instance, {"basePoints": [
            {"mode": "event", "eventName": config.event_name("last_shot", "COMPLETED"), "points": 10000}
        ]})
        self.command("REQUEST_START_GAME")
        self.command("REQUEST_ADD_PLAYER")
        self.sensor("launch")
        self.emit("START")
        game.ingest(self.instance, "DRAIN_CLOSED", source, {"_hardwareIngress": True, "eventType": "CLOSED", "seq": 7})
        self.assertEqual(game.read_rules_game(self.instance)["currentPlayer"], 2)
        self.assertEqual(self.snapshot()[1]["1"]["score"], 10000)
        self.assertEqual(self.snapshot()[1]["2"]["score"], 0)

    def test_audio_override_restarts_previous_track_and_deduplicates(self):
        from threading import Event
        from types import SimpleNamespace
        from pinballctl.runtime.audio.runtime import AudioEngine

        engine = AudioEngine(self.instance)
        engine._active["normal"] = SimpleNamespace(playback_id="normal", cue_id="base", bus="music",
                                                   preview=False, started_at_ms=0, stop_evt=Event())
        cfg = {"cues": [{"id": "base", "bus": "music"}, {"id": "mission", "bus": "music"}]}
        start = {"_eventId": "start", "modeId": "chase", "_modeEffects": {"music": "mission"}}
        end = {"_eventId": "end", "modeId": "chase", "_modeEffects": {"releaseMusic": True}}
        with patch.object(engine, "play", return_value={"ok": True}) as play, patch.object(engine, "_stop_handle"), \
             patch.object(engine, "_wait_for_playback_ids_stopped"):
            engine.apply_mode_cues(cfg, "START", start)
            engine.apply_mode_cues(cfg, "START", start)
            engine.apply_mode_cues(cfg, "END", end)
        self.assertEqual([args.args[1]["id"] for args in play.call_args_list], ["mission", "base"])

    def test_mode_completion_uses_only_the_mode_sound_and_plays_scene_after_cleanup(self):
        self.define([mode("chase", [event("START")], [
            step("left", "LEFT", scene="left", cue="hit"),
            step("right", "RIGHT", scene="right", cue="final_hit", gate="previous"),
        ], completionScene="celebrate", completionCue="win")])
        save_scoring_config(self.instance, {"basePoints": [
            {"mode": "event", "eventName": config.event_name("chase", "COMPLETED"), "points": 10000}
        ]})
        self.command("REQUEST_START_GAME")
        self.sensor("launch")
        self.emit("START")
        self.emit("LEFT")
        for _ in range(2):
            self.emit("RIGHT", ident="finishing-hit")
        left, right = self.mode_results("chase", "STEP_COMPLETED")
        self.assertEqual(left["_modeEffects"]["cue"], "hit")
        self.assertNotIn("cue", right["_modeEffects"])
        ended, = self.mode_results("chase", "ENDED")
        self.assertEqual(ended["_modeEffects"]["cue"], "win")
        self.assertEqual(self.snapshot()[1]["1"]["score"], 10000)
        calls = []
        with patch("pinballctl.runtime.lighting.runtime.stop_scene", side_effect=lambda scene, **kw: calls.append(("stop", scene))), \
             patch("pinballctl.runtime.lighting.runtime.play_scene", side_effect=lambda root, scene, **kw: calls.append(("play", scene))):
            runtime.dispatch_effects(self.instance, ended)
        self.assertEqual(calls, [("stop", "right"), ("play", "celebrate")])

    def test_drain_and_timeout_skip_completion_cues(self):
        self.define([mode("chase", [event("START")], [step("left", "LEFT", scene="left")],
                          durationMs=1000, completionScene="celebrate", completionCue="win")])
        self.command("REQUEST_START_GAME")
        self.sensor("launch")
        self.emit("START")
        self.clock += 1000
        runtime.tick(self.instance)
        self.emit("START")
        self.sensor("drain")
        self.assertEqual(self.mode_results("chase", "COMPLETED"), [])
        for result in self.mode_results("chase", "ENDED"):
            self.assertEqual(result["_modeEffects"], {"stopScenes": ["left"], "releaseMusic": False})
        self.assertEqual([item["reason"] for item in self.mode_results("chase", "ENDED")], ["timeout", "turn_end"])

    def test_legacy_final_sound_moves_to_the_end_of_the_mode(self):
        self.define([mode("chase", [event("START")], [step("last", "LEFT", cue="final_hit")])])
        self.command("REQUEST_START_GAME")
        self.sensor("launch")
        self.emit("START")
        self.emit("LEFT")
        result, = self.mode_results("chase", "STEP_COMPLETED")
        self.assertNotIn("cue", result["_modeEffects"])
        ended, = self.mode_results("chase", "ENDED")
        self.assertEqual(ended["_modeEffects"]["cue"], "final_hit")

    def test_mode_completion_cue_validation(self):
        original = mode("chase", [event("START")], [step("left", "LEFT")])
        with self.assertRaisesRegex(ValueError, "Lighting scene"):
            self.define([{**original, "completionScene": "missing"}])
        with self.assertRaisesRegex(ValueError, "completion sound"):
            self.define([{**original, "completionCue": "music"}])
