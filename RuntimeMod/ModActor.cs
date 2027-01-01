using System.Collections.Generic;
using NeoRune;
using UE.AssetRegistry;
using UE.CoreUObject;
using UE.Engine;
using UE.InputCore;

namespace UnlockAllCosmetics;

[ModSetting.Heading("Cosmetic discovery")]
[ModSetting.Text("Scans the game's live Asset Registry for capes, pets and hero skins.")]
[ModSetting.EventButton("rescan", "Scan cosmetic data assets", ButtonText = "Scan cosmetics")]
[ModSetting.EventButton("full_audit", "Audit every registered asset. This can take longer.", ButtonText = "Full asset audit")]
public class ModActor : AActor, IModSettings
{
    protected override void ReceiveBeginPlay()
    {
        Log.Write($"[UnlockAllCosmetics] Loaded in {World.LevelName(this)}; scheduling runtime scan.");
        // The normal scan is class-filtered and runs after the level has initialized.
        Timer.Start(this, nameof(ScanCosmetics), 1.0f, false);
    }

    public void OnSettingChanged(string id, string value)
    {
        // This mod currently has no editable scalar settings.
    }

    public void OnKeybindChanged(string id, FKey key, FKey secondaryKey)
    {
        // No keybinds are currently registered.
    }

    public void OnButtonPressed(string id)
    {
        if (id == "rescan")
        {
            ScanCosmetics();
        }
        else if (id == "full_audit")
        {
            AuditAllRegisteredAssets();
        }
    }

    public void OnSettingsReset()
    {
        // No persisted settings to reset.
    }

    void ScanCosmetics()
    {
        var registry = UAssetRegistryHelpers.GetAssetRegistry();
        if (registry == null)
        {
            Log.Write("[UnlockAllCosmetics] Asset Registry is not available in this level.");
            GameUI.Toast(this, "Cosmetic scan could not access the Asset Registry.", 6f);
            return;
        }

        // Query DataAsset and derived classes for the generated item/cosmetic PrimaryDataAssets.
        var baseDataAsset = new FTopLevelAssetPath
        {
            PackageName = "/Script/Engine",
            AssetName = "DataAsset"
        };

        registry.GetAssetsByClass(baseDataAsset, out var dataAssets, true);

        var capes = new List<string>();
        var pets = new List<string>();
        var heroSkins = new List<string>();
        var otherCosmetics = new List<string>();

        foreach (var asset in dataAssets)
        {
            var assetName = asset.AssetName.ToString();
            var normalizedName = assetName.ToLower();
            var packageName = asset.PackageName.ToString();
            var objectPath = packageName + "." + assetName;

            if (normalizedName.StartsWith("sw_item_cosmetic_cape_"))
            {
                capes.Add(objectPath);
            }
            else if (normalizedName.StartsWith("sw_item_cosmetic_pet_"))
            {
                pets.Add(objectPath);
            }
            else if (normalizedName.StartsWith("sw_skin_"))
            {
                heroSkins.Add(objectPath);
            }
            else if (normalizedName.StartsWith("sw_item_cosmetic_"))
            {
                otherCosmetics.Add(objectPath);
            }
        }

        capes.Sort();
        pets.Sort();
        heroSkins.Sort();
        otherCosmetics.Sort();

        Log.Write($"[UnlockAllCosmetics] Runtime scan complete in {World.LevelName(this)}.");
        Log.Write($"[UnlockAllCosmetics] Found {capes.Count} cape assets, {pets.Count} pet assets, {heroSkins.Count} hero skin assets, and {otherCosmetics.Count} other cosmetic assets.");

        foreach (var cape in capes) Log.Write("[UnlockAllCosmetics] CAPE " + cape);
        foreach (var pet in pets) Log.Write("[UnlockAllCosmetics] PET " + pet);
        foreach (var skin in heroSkins) Log.Write("[UnlockAllCosmetics] HERO_SKIN " + skin);
        foreach (var cosmetic in otherCosmetics) Log.Write("[UnlockAllCosmetics] COSMETIC " + cosmetic);

        GameUI.Toast(
            this,
            $"Cosmetic scan complete: {capes.Count} capes, {pets.Count} pets, {heroSkins.Count} hero skins, {otherCosmetics.Count} other cosmetics.",
            7f
        );
    }

    void AuditAllRegisteredAssets()
    {
        var registry = UAssetRegistryHelpers.GetAssetRegistry();
        if (registry == null)
        {
            Log.Write("[UnlockAllCosmetics] Full audit failed: Asset Registry is unavailable.");
            GameUI.Toast(this, "Full asset audit could not access the Asset Registry.", 6f);
            return;
        }

        // This is intentionally manual: Unreal warns that GetAllAssets can be slow.
        // It can reveal skin assets and plugin assets that the DataAsset class query misses.
        var succeeded = registry.GetAllAssets(out var allAssets, false);
        if (!succeeded)
        {
            Log.Write("[UnlockAllCosmetics] Full audit failed: GetAllAssets returned false.");
            GameUI.Toast(this, "Full asset audit failed. Check the mod log.", 6f);
            return;
        }

        var matches = new List<string>();
        var capes = 0;
        var pets = 0;
        var skins = 0;
        var otherCosmetics = 0;

        foreach (var asset in allAssets)
        {
            var assetName = asset.AssetName.ToString();
            var normalizedName = assetName.ToLower();
            var packageName = asset.PackageName.ToString();
            var objectPath = packageName + "." + assetName;

            if (normalizedName.StartsWith("sw_item_cosmetic_cape_"))
            {
                capes++;
                matches.Add("CAPE " + objectPath);
            }
            else if (normalizedName.StartsWith("sw_item_cosmetic_pet_"))
            {
                pets++;
                matches.Add("PET " + objectPath);
            }
            else if (normalizedName.StartsWith("sw_skin_"))
            {
                skins++;
                matches.Add("HERO_SKIN " + objectPath);
            }
            else if (normalizedName.StartsWith("sw_item_cosmetic_"))
            {
                otherCosmetics++;
                matches.Add("COSMETIC " + objectPath);
            }
        }

        matches.Sort();
        Log.Write($"[UnlockAllCosmetics] Full Asset Registry audit inspected {allAssets.Count} registered assets.");
        Log.Write($"[UnlockAllCosmetics] Full audit found {capes} capes, {pets} pets, {skins} hero skins and {otherCosmetics} other cosmetics.");

        foreach (var match in matches)
        {
            Log.Write("[UnlockAllCosmetics] AUDIT " + match);
        }

        GameUI.Toast(
            this,
            $"Full audit complete: {capes} capes, {pets} pets, {skins} hero skins. See mod log.",
            8f
        );
    }
}
