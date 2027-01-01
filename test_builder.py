import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from builder import build, patch, OUTPUT


def row(tag, flag=False):
    return {"TypeTag": {"TagName": tag}, "AvailabilityData": {
        "bAlwaysAvailable": flag, "UpsellProduct": {"TagName": "keep"}}}


class Tests(unittest.TestCase):
    def test_selective(self):
        rows = [row("SW.Item.Cosmetic.Cape.Base"), row("SW.Item.Cosmetic.Cape.Test"),
                row("SW.Item.Cosmetic.Cape.Open", True)]
        result, tags = patch(json.dumps(rows).encode(), "ItemDefinitionCape")
        rows[1]["AvailabilityData"]["bAlwaysAvailable"] = True
        self.assertEqual(json.loads(result), rows)
        self.assertEqual(tags, ["SW.Item.Cosmetic.Cape.Test"])

    def test_invalid(self):
        for item in [row("SW.Other"), row("SW.Skin.Invalid", "false")]:
            with self.assertRaises(ValueError):
                patch(json.dumps([item]).encode(), "SkinDefinition")

    def test_package(self):
        tool = Path("repak.exe").resolve()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "input"
            path = data / "Dungeons/Plugins/GameFeatures/R3/Content/Spicewood/Core/DataTables/UFS"
            path.mkdir(parents=True)
            (path / "DT_R3SkinDefinition.json").write_text(json.dumps([row("SW.Skin.Test")]))
            (path / "other.json").write_text("[]")
            source = root / "fixture.pak"
            subprocess.run([tool, "pack", "--version", "V11", data, source], check=True)
            build(tool, source, None, root / OUTPUT)
            listing = subprocess.check_output([tool, "list", root / OUTPUT]).splitlines()
            self.assertEqual(len(listing), 1)
            with self.assertRaises(ValueError):
                build(tool, source, None, root / OUTPUT)
