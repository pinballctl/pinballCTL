import io
import signal
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from pinballctl import cli
from pinballctl.runtime.ops import service


class CliLifecycleTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict("os.environ", {"XDG_STATE_HOME": directory}))
        self.enterContext(patch.object(cli, "_has_systemd", return_value=False))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(redirect_stderr(io.StringIO()))

    def run_cli(self, *args):
        with patch.object(sys, "argv", ["pinballctl", *args]):
            cli.main()

    def test_help_lists_component_actions(self):
        for args in ((), ("all",), ("webapp",), ("bridge",), ("godot",)):
            with self.subTest(args=args), self.assertRaises(SystemExit) as exit_info:
                self.run_cli(*args, "--help")
            self.assertEqual(exit_info.exception.code, 0)
        self.assertIn("{all,webapp,bridge,godot} {start,stop,restart}", " ".join(self.output.getvalue().split()))

    def test_manual_lifecycle_targets_only_requested_components(self):
        for target, components in (
            ("all", ("webapp", "bridge", "godot")),
            ("webapp", ("webapp",)),
            ("bridge", ("bridge",)),
            ("godot", ("godot",)),
        ):
            for action in ("start", "stop", "restart"):
                with (
                    self.subTest(target=target, action=action),
                    patch.object(cli, "_start_component") as start,
                    patch.object(cli, "_stop_component") as stop,
                ):
                    self.run_cli(target, action)
                    self.assertEqual([call.args[0] for call in start.call_args_list],
                                     list(components) if action != "stop" else [])
                    self.assertEqual([call.args[0] for call in stop.call_args_list],
                                     list(components) if action != "start" else [])

    def test_installed_units_handle_component_commands(self):
        with (
            patch.object(cli, "_has_systemd", return_value=True),
            patch.object(service, "_unit_exists", return_value=True),
            patch.object(service, "print_service_status"),
            patch.object(service, "_systemctl") as systemctl,
            patch.object(cli, "_run_manual_lifecycle") as manual,
        ):
            self.run_cli("godot", "restart")
            systemctl.assert_called_once_with("restart", service.MEDIA_UNIT)
            manual.assert_not_called()
            systemctl.reset_mock()
            self.run_cli("all", "start")
            systemctl.assert_called_once_with(
                "start", service.RUNTIME_TARGET, service.WEB_UNIT, service.BRIDGE_UNIT, service.MEDIA_UNIT
            )
            with self.assertRaises(SystemExit) as exit_info:
                self.run_cli("webapp", "start", "--port", "9999")
            self.assertEqual(exit_info.exception.code, 2)

    def test_foreground_bridge_and_web_only_aliases_still_work(self):
        with (
            patch.object(cli, "run_bridge") as bridge,
            patch.object(cli, "_start_web") as start_web,
            patch.object(cli, "_signal_web_only") as signal_web,
        ):
            self.run_cli("bridge", "--port", "/dev/test", "--baud", "230400")
            bridge.assert_called_once_with(port="/dev/test", baud=230400)
            self.run_cli("start", "--web-only", "--port", "9999")
            self.assertEqual(start_web.call_args.args[0].port, 9999)
            self.run_cli("reload", "--web-only")
            self.run_cli("stop", "--web-only")
            self.assertEqual([call.args[1] for call in signal_web.call_args_list], [signal.SIGHUP, signal.SIGTERM])

    def test_unlocked_bridge_metadata_cannot_stop_another_process(self):
        cli._bridge_lockfile().write_text("pid=12345 port=/dev/test\n")
        pidfile = cli._default_bridge_pidfile()
        pidfile.write_text("12345")
        with patch.object(cli.os, "kill") as kill:
            self.run_cli("bridge", "stop")
            kill.assert_not_called()
        self.assertFalse(pidfile.exists())

    def test_restart_does_not_start_a_component_that_failed_to_stop(self):
        with (
            patch.object(cli, "_stop_component", side_effect=RuntimeError("stop failed")),
            patch.object(cli, "_start_component") as start,
            self.assertRaises(SystemExit) as exit_info,
        ):
            self.run_cli("godot", "restart")
        self.assertEqual(exit_info.exception.code, 1)
        start.assert_not_called()
