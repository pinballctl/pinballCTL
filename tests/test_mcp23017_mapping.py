import json
import struct
import tempfile
import unittest
from pathlib import Path

from pinballctl.runtime.ops.mapping_blob import build_mapping_blob_bytes, mcp23017_bindings


class Mcp23017MappingTests(unittest.TestCase):
    def build(self, mapping):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mapping.json"
            path.write_text(json.dumps(mapping))
            return build_mapping_blob_bytes(path)

    def test_legacy_mappings_keep_original_versions(self):
        uid = "ESP__MAIN__GPIO__16"
        self.assertEqual(self.build({uid: {"function": "Button"}})[2], 5)
        self.assertEqual(self.build({uid: {"function": "Button", "buttonIdleLevel": "HIGH"}})[2], 6)

    def test_uses_version_7_and_keeps_channel_separate_from_rule_target(self):
        mapping = {"ESP__EXP_I2C0_ADDR20__MCP23017__A2": {
            "function": "Button", "buttonIdleLevel": "HIGH", "componentId": "orbit",
        }}
        blob = self.build(mapping)
        self.assertEqual(blob[2], 7)
        self.assertEqual(struct.unpack_from("<HH", blob, 12), (0, 1))
        self.assertTrue(blob[16:].startswith(b"\x05orbit"))
        self.assertEqual(blob[-2:], bytes([2, 2]))

    def test_rejects_outputs_reserved_channels_and_bus_conflicts(self):
        uid = "ESP__EXP_I2C0_ADDR20__MCP23017__A0"
        for mapping, expected in (
            ({uid: {"function": "LED"}}, "mcp23017_input_only"),
            ({uid[:-1] + "7": {"function": "Button"}}, "mcp23017_input_only"),
            ({uid: {"function": "Button"}, "ESP__MAIN__GPIO__12": {"function": "Button"}},
             "mcp23017_bus_conflict"),
        ):
            with self.subTest(mapping=mapping), self.assertRaisesRegex(ValueError, expected):
                self.build(mapping)

    def test_shared_display_bus_works_without_gpio_safe_state_entries(self):
        mapping = {
            "ESP__EXP_I2C0_ADDR20__MCP23017__A0": {"function": "Button"},
            "ESP__MAIN__GPIO__12": {"function": "LCD Display", "componentRole": "SDA",
                                     "componentId": "display", "i2cAddress": "0x27", "safety": "LOW"},
            "ESP__MAIN__GPIO__13": {"function": "LCD Display", "componentRole": "SCL",
                                     "componentId": "display", "safety": "LOW"},
        }
        self.assertEqual(len(mcp23017_bindings(mapping)), 1)
        self.assertEqual(struct.unpack_from("<HH", self.build(mapping), 12), (0, 2))
        mapping["ESP__MAIN__GPIO__12"]["i2cAddress"] = "0x20"
        with self.assertRaisesRegex(ValueError, "mcp23017_bus_conflict"):
            self.build(mapping)
