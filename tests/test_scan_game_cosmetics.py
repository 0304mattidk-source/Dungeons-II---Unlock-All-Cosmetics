import tempfile
import unittest
from pathlib import Path

from scan_game_cosmetics import classify_asset_path, make_report, parse_asset_registry, scan_extracted_assets


class ScanGameCosmeticsTests(unittest.TestCase):
    def test_classifies_cape_pet_and_other(self):
        self.assertEqual(classify_asset_path("/Game/Folder/SW_Item_Cosmetic_Cape_SnowGolem"), "cape")
        self.assertEqual(classify_asset_path("/Game/Folder/SW_Item_Cosmetic_Pet_Blub"), "pet")
        self.assertEqual(classify_asset_path("/Game/Folder/SW_Item_Cosmetic_Emote_Test"), "other_cosmetic")
        self.assertIsNone(classify_asset_path("/Game/Folder/SW_Item_Property_Cosmetic_Cape"))

    def test_parses_registry_entries(self):
        registry_text = (
            'asset_class: "SW_Item_Cosmetic_Cape"\n'
            'package_name: "/Game/Spicewood/_Generated_/SW_Item_Cosmetic_Cape_Twisted"\n'
            'asset_class: "SW_Item_Cosmetic_Pet"\n'
            'package_name: "/Game/Spicewood/_Generated_/SW_Item_Cosmetic_Pet_Blub"\n'
            'asset_class: "SW_Item_Property_Cosmetic"\n'
            'package_name: "/Game/Spicewood/_Generated_/SW_Item_Property_Cosmetic_Cape"\n'
        )
        results = parse_asset_registry(registry_text)
        self.assertEqual([item["category"] for item in results], ["cape", "pet"])
        self.assertEqual(len(results), 2)

    def test_fmodel_fixture_has_nine_capes_and_four_pets(self):
        fixture = Path(__file__).parent / "fixtures" / "fmodel_cosmetic_search.txt"
        paths = [
            line.strip()
            for line in fixture.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in paths:
                file_path = root / relative
                file_path.parent.mkdir(parents=True, exist_ok=True)
                if file_path.suffix == ".uasset":
                    file_path.write_bytes(b"fixture")
            found = scan_extracted_assets(root)
        report = make_report(found, "test fixture")
        self.assertEqual(report["counts"]["cape"], 9)
        self.assertEqual(report["counts"]["pet"], 4)
        self.assertEqual(report["counts"]["other_cosmetic"], 0)

    def test_scan_extracted_assets_ignores_support_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "SW_Item_Cosmetic_Cape_Hero.uasset").write_bytes(b"")
            (root / "SW_Item_Property_Cosmetic_Cape.uasset").write_bytes(b"")
            (root / "CosmeticsSubsystem.uplugin").write_text("{}", encoding="utf-8")
            found = scan_extracted_assets(root)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["category"], "cape")


if __name__ == "__main__":
    unittest.main()
