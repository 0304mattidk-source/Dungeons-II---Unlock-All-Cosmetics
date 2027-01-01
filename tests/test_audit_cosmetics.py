import tempfile
import unittest
from pathlib import Path

from audit_cosmetics import candidate_tokens, matching_keywords, scan_directory


class CosmeticAuditTests(unittest.TestCase):
    def test_matching_keywords_is_case_insensitive(self):
        self.assertEqual(matching_keywords("Characters/Hero_Cape_A.uasset"), ["cape", "hero"])

    def test_candidate_tokens_finds_ascii_names(self):
        data = b"SomeHeader\x00PH_Cape_Hammer\x00OtherData"
        self.assertIn("PH_Cape_Hammer", candidate_tokens(data))

    def test_candidate_tokens_finds_utf16le_names(self):
        data = "BP_Hero_Skin_01".encode("utf-16le")
        self.assertIn("BP_Hero_Skin_01", candidate_tokens(data))

    def test_scan_reports_file_path_and_embedded_candidates(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            asset = root / "Characters" / "DT_Cosmetics.uasset"
            asset.parent.mkdir(parents=True)
            asset.write_bytes(b"CosmeticTable\x00Cape_Iron_Golem\x00")

            report = scan_directory(root, 1024)

            self.assertEqual(report["files_scanned"], 1)
            self.assertEqual(len(report["matches"]), 1)
            self.assertEqual(report["matches"][0]["path"], "Characters/DT_Cosmetics.uasset")
            self.assertIn("Cape_Iron_Golem", report["matches"][0]["embedded_candidates"])


if __name__ == "__main__":
    unittest.main()
