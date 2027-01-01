using NeoRune;
using UE.AssetRegistry;
using UE.CoreUObject;
using UE.Engine;

namespace UnlockAllCosmetics;

[ModSetting.Heading("Cosmetic inventory")]
[ModSetting.Text("Checks loaded game data against the installed cosmetic tables. New items may need a mod update.")]
[ModSetting.EventButton("scan", "Find capes, pets and hero skins", ButtonText = "Scan cosmetics")]
public class ModActor : AActor, IModSettings
{
    public void OnButtonPressed(string id)
    {
        if (id != "scan") return;
        var registry = UAssetRegistryHelpers.GetAssetRegistry();
        if (registry == null)
        {
            GameUI.Toast(this, "Cosmetic data unavailable. Try again in camp.", 6f);
            return;
        }
        var type = new FTopLevelAssetPath { PackageName = "/Script/Engine", AssetName = "DataAsset" };
        registry.GetAssetsByClass(type, out var assets, true);
        int capes = 0;
        int pets = 0;
        int skins = 0;
        int unknown = 0;
        foreach (var asset in assets)
        {
            var name = asset.AssetName.ToString().ToLower();
            if (name.StartsWith("sw_item_cosmetic_cape_")) capes++;
            else if (name.StartsWith("sw_item_cosmetic_pet_")) pets++;
            else if (name.StartsWith("sw_skin_")) skins++;
            else if (!name.StartsWith("sw_item_cosmetic_")) continue;

            if (!Known(name))
            {
                unknown++;
                Log.Write("[UnlockAllCosmetics] Outside snapshot: " + asset.PackageName.ToString());
            }
        }
        if (capes + pets + skins + unknown == 0)
        {
            GameUI.Toast(this, "No cosmetic data found. Try again in camp.", 6f);
            return;
        }
        GameUI.Toast(this, $"Found {capes} capes, {pets} pets, {skins} skins. Outside this version: {unknown}.", 9f);
    }

    bool Known(string name)
    {
        // Generated from the six release tables.
        if (name == "sw_item_cosmetic_cape_corruptedcreeper") return true;
        if (name == "sw_item_cosmetic_cape_hero") return true;
        if (name == "sw_item_cosmetic_cape_mojang") return true;
        if (name == "sw_item_cosmetic_cape_nacreous") return true;
        if (name == "sw_item_cosmetic_cape_sliceslayer") return true;
        if (name == "sw_item_cosmetic_cape_snowgolem") return true;
        if (name == "sw_item_cosmetic_cape_soul") return true;
        if (name == "sw_item_cosmetic_cape_special") return true;
        if (name == "sw_item_cosmetic_cape_twisted") return true;
        if (name == "sw_item_cosmetic_pet_babynuzzle") return true;
        if (name == "sw_item_cosmetic_pet_blub") return true;
        if (name == "sw_item_cosmetic_pet_slimesupreme") return true;
        if (name == "sw_item_cosmetic_pet_twistedchicken") return true;
        if (name == "sw_skin_alexpreorder") return true;
        if (name == "sw_skin_brown") return true;
        if (name == "sw_skin_classicadriene") return true;
        if (name == "sw_skin_classichal") return true;
        if (name == "sw_skin_classichex") return true;
        if (name == "sw_skin_classicvalorie") return true;
        if (name == "sw_skin_darian") return true;
        if (name == "sw_skin_eshe") return true;
        if (name == "sw_skin_esperanza") return true;
        if (name == "sw_skin_gray") return true;
        if (name == "sw_skin_green") return true;
        if (name == "sw_skin_greta") return true;
        if (name == "sw_skin_healer") return true;
        if (name == "sw_skin_healerdeluxe") return true;
        if (name == "sw_skin_javier") return true;
        if (name == "sw_skin_mint") return true;
        if (name == "sw_skin_nuru") return true;
        if (name == "sw_skin_pearl") return true;
        if (name == "sw_skin_pink") return true;
        if (name == "sw_skin_pizzachef") return true;
        if (name == "sw_skin_plum") return true;
        if (name == "sw_skin_purple") return true;
        if (name == "sw_skin_qamar") return true;
        if (name == "sw_skin_ranger") return true;
        if (name == "sw_skin_rangerdeluxe") return true;
        if (name == "sw_skin_silver") return true;
        if (name == "sw_skin_stevepreorder") return true;
        if (name == "sw_skin_tank") return true;
        if (name == "sw_skin_tankdeluxe") return true;
        if (name == "sw_skin_valorie") return true;
        if (name == "sw_skin_valoriedeluxe") return true;
        if (name == "sw_skin_violet") return true;
        if (name == "sw_skin_yellow") return true;
        return false;
    }
}
