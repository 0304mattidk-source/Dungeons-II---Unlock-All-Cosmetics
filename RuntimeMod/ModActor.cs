using System.Collections.Generic;
using NeoRune;
using UE.AssetRegistry;
using UE.CoreUObject;
using UE.Engine;

namespace UnlockAllCosmetics;

[ModSetting.Heading("Cosmetic discovery")]
[ModSetting.Text("runtime_info", "Runtime scan", "Scans the game's live Asset Registry when a level loads.")]
[ModSetting.EventButton("rescan", "Scan cosmetics again", ButtonText = "Scan now")]
public class ModActor : AActor, IModSettings
{
    protected override void ReceiveBeginPlay()
    {
        Log.Write($"[UnlockAllCosmetics] Loaded in {World.LevelName(this)}; scheduling runtime scan.");
        // Let the level finish initializing before querying the game's registry.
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

        // Every target cosmetic shown in FModel is a generated PrimaryDataAsset.
        // Querying DataAsset with subclasses enabled also catches custom game/plugin subclasses.
        var baseDataAsset = new FTopLevelAssetPath
        {
            PackageName = "/Script/Engine",
            AssetName = "DataAsset"
        };

        registry.GetAssetsByClass(baseDataAsset, out var dataAssets, true);

        var capes = new List<string>();
        var pets = new List<string>();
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
            else if (normalizedName.StartsWith("sw_item_cosmetic_"))
            {
                otherCosmetics.Add(objectPath);
            }
        }

        capes.Sort();
        pets.Sort();
        otherCosmetics.Sort();

        Log.Write($"[UnlockAllCosmetics] Runtime scan complete in {World.LevelName(this)}.");
        Log.Write($"[UnlockAllCosmetics] Found {capes.Count} cape assets, {pets.Count} pet assets, and {otherCosmetics.Count} other cosmetic assets.");

        foreach (var cape in capes)
        {
            Log.Write("[UnlockAllCosmetics] CAPE " + cape);
        }

        foreach (var pet in pets)
        {
            Log.Write("[UnlockAllCosmetics] PET " + pet);
        }

        foreach (var cosmetic in otherCosmetics)
        {
            Log.Write("[UnlockAllCosmetics] COSMETIC " + cosmetic);
        }

        GameUI.Toast(
            this,
            $"Cosmetic scan complete: {capes.Count} capes, {pets.Count} pets, {otherCosmetics.Count} other cosmetics.",
            7f
        );
    }
}
