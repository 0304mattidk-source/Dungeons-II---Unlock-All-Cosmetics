import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RuntimeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / "RuntimeMod" / "ModActor.cs").read_text(encoding="utf-8")
        cls.project = (ROOT / "RuntimeMod" / "UnlockAllCosmetics.csproj").read_text(encoding="utf-8")
        cls.build = (ROOT / "scripts" / "build-local.ps1").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.research = (ROOT / "docs" / "COSMETIC_RESEARCH.md").read_text(encoding="utf-8")
        cls.release = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")

    def test_scans_asset_registry_inside_game_mod_actor(self):
        self.assertIn("public class ModActor : AActor", self.source)
        self.assertIn("ReceiveBeginPlay()", self.source)
        self.assertIn("UAssetRegistryHelpers.GetAssetRegistry()", self.source)
        self.assertIn("registry.GetAssetsByClass", self.source)
        self.assertIn("using UE.InputCore;", self.source)

    def test_discovers_capes_pets_and_hero_skins(self):
        self.assertIn('StartsWith("sw_item_cosmetic_cape_")', self.source)
        self.assertIn('StartsWith("sw_item_cosmetic_pet_")', self.source)
        self.assertIn('StartsWith("sw_skin_")', self.source)
        self.assertIn('StartsWith("sw_item_cosmetic_")', self.source)

    def test_full_registry_audit_is_manual_and_covers_all_registered_assets(self):
        self.assertIn('[ModSetting.EventButton("full_audit"', self.source)
        self.assertIn('else if (id == "full_audit")', self.source)
        self.assertIn("registry.GetAllAssets(out var allAssets, false)", self.source)
        self.assertNotIn(".Sort()", self.source)
        self.assertIn("AuditAllRegisteredAssets();", self.source)
        self.assertIn("Full Asset Registry audit inspected", self.source)

    def test_normal_scan_runs_automatically_and_can_be_repeated(self):
        self.assertIn('Timer.Start(this, nameof(ScanCosmetics)', self.source)
        self.assertIn('[ModSetting.EventButton("rescan"', self.source)
        self.assertIn('if (id == "rescan")', self.source)

    def test_release_workflow_builds_on_main_and_publishes_version_tags(self):
        self.assertIn('branches:', self.release)
        self.assertIn('- main', self.release)
        self.assertIn('- "v*"', self.release)
        self.assertIn('runs-on: windows-latest', self.release)
        self.assertIn('setup-dotnet@v4', self.release)
        self.assertIn('Release/UnlockAllCosmetics.zip', self.release)
        self.assertIn('softprops/action-gh-release@v2', self.release)

    def test_requested_feature_scope_is_preserved_in_documentation(self):
        for phrase in ("capes", "hero skins", "pets", "event/limited-edition", "hidden/unused"):
            self.assertIn(phrase.lower(), self.readme.lower())
        for phrase in ("Pizza Cook", "Snow Golem", "Nacreous", "Domino", "R3"):
            self.assertIn(phrase.lower(), self.research.lower())

    def test_project_uses_blueprint_loader_compatible_neorune_output(self):
        self.assertIn('Project Sdk="NeoRune.Sdk/2.0.0"', self.project)
        self.assertIn("<NeoRuneModTitle>Unlock All Cosmetics</NeoRuneModTitle>", self.project)
        self.assertIn("NeoRuneInstall=false", self.build)

    def test_packaging_contains_the_three_unreal_package_files(self):
        for suffix in ("pak", "utoc", "ucas"):
            self.assertIn(f"UnlockAllCosmetics_P.{suffix}", self.build)


if __name__ == "__main__":
    unittest.main()
