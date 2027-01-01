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

class OfflineTests(unittest.TestCase):
    def test_future_cosmetic_and_busy_game(self):
        import offline
        tool = Path("repak.exe").resolve()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "Dungeons-Test.pak"
            target = root / "~mods" / OUTPUT
            target.parent.mkdir()
            target.write_bytes(b"old")
            data = root / "input"
            path = "Dungeons/Plugins/GameFeatures/R9/Content/Spicewood/Core/DataTables/UFS/DT_R9SkinDefinition.json"
            (data / path).parent.mkdir(parents=True)
            (data / path).write_text(json.dumps([row("SW.Skin.Future")]))
            subprocess.run([tool, "pack", "--version", "V11", data, source], check=True)
            args = build, tool, source, None, target
            self.assertFalse(offline.install(*args, busy=lambda: True))
            self.assertEqual(target.read_bytes(), b"old")
            self.assertTrue(offline.install(*args, busy=lambda: False))
            self.assertEqual(target.with_suffix(".pak.bak").read_bytes(), b"old")
            result = subprocess.check_output([tool, "get", target, path])
            self.assertEqual(json.loads(result), [row("SW.Skin.Future", True)])

    def test_no_download_fallback(self):
        import offline
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(FileNotFoundError):
                offline.verified_copy(root / "missing", root, offline.DLL)
            (root / "wrong").write_bytes(b"bad")
            with self.assertRaises(ValueError):
                offline.verified_copy(root / "wrong", root, offline.DLL)
            self.assertFalse((root / offline.DLL).exists())
