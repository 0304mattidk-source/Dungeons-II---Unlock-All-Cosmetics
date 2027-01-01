# Cosmetic research — Minecraft Dungeons II

**Last researched:** 1 January 2027  
**Purpose:** identify cosmetic asset families, official reward conditions, DLC dependencies, promotions, and candidates that need an in-game check before changing unlock behavior.

This document distinguishes three kinds of evidence:

- **Official:** Mojang/Minecraft announcements and support pages. These establish the published reward rules.
- **Game-file/community catalogue:** useful for internal IDs and names, but it is secondary research and may be incomplete or wrong.
- **Runtime-confirmation needed:** the asset must be found in the active game's Asset Registry and its metadata/references inspected. A file existing on disk does not prove that the game has mounted it or considers it selectable.

## Findings from the supplied FModel paths

The paths supplied for this project contain at least:

- **9 cape data assets:** Twisted, Nacreous, Snow Golem, Mojang, Soul, Hero, Special, Slice Slayer, Corrupted Creeper.
- **4 pet data assets:** Twisted Chicken, Slime Supreme, Baby Nuzzle, Blub.
- **2 property-definition assets:** `SW_Item_Property_Cosmetic_Cape` and `SW_Item_Property_Cosmetic_Pet`. These describe cosmetic properties; they are not cosmetic rewards themselves.
- **1 Wwise UI sound:** `sfx_ui_inventoryFilterCosmetics_Play`. This is an audio event, not a cosmetic.
- **1 plugin descriptor:** `CosmeticsSubsystem.uplugin`. This is a strong lead for the game's cosmetic logic, but the descriptor alone does not reveal the subsystem's ownership functions.
- Three cosmetic paths are under `Plugins/GameFeatures/R3` (Nacreous Cape, Snow Golem Cape and Baby Nuzzle Pet). The runtime audit needs to establish whether the R3 game feature is mounted/registered in the current level. A plugin asset on disk may not be present in the active registry.

## Cape inventory

| Internal ID | Name | Published/researched classification | What still needs confirming |
|---|---|---|---|
| `SW_Item_Cosmetic_Cape_Twisted` | Twisted Cape | Pre-order reward | Existing entitlement visibility and inventory registration |
| `SW_Item_Cosmetic_Cape_Soul` | Soul Cape | Deluxe Edition reward | Deluxe entitlement check |
| `SW_Item_Cosmetic_Cape_Hero` | Hero Cape | Legacy Minecraft Dungeons activity reward; same Microsoft account rules | Whether a qualifying legacy entitlement is already present |
| `SW_Item_Cosmetic_Cape_CorruptedCreeper` | Corrupted Creeper Cape | Promotional/community event reward | Event distribution and grant history |
| `SW_Item_Cosmetic_Cape_SnowGolem` | Snow Golem Cape | Promotion code reward; published redemption period ended 31 Dec 2026 | Existing redeemed entitlement; do not assume an unredeemed code can still be claimed |
| `SW_Item_Cosmetic_Cape_SliceSlayer` | Slice Slayer Cape | Domino's campaign reward | Promo item metadata and entitlement mapping |
| `SW_Item_Cosmetic_Cape_Nacreous` | Nacreous Cape | The Humblers Awaken DLC | DLC feature mount and DLC entitlement |
| `SW_Item_Cosmetic_Cape_Mojang` | Mojang Cape | Community catalogue labels it staff-only | Confirm whether it is internal/test-only or a real grantable reward |
| `SW_Item_Cosmetic_Cape_Special` | Special Cape | Requirement currently unknown in the community catalogue | Inspect metadata, references and grant rules |

Official cape and promo eligibility sources are listed below. The promotion dates matter: the Snow Golem and Hero Cape campaigns had 31 December 2026 cutoffs. The Corrupted Creeper Cape is described as an event reward, so its availability may differ by event.

## Pet inventory

| Internal ID | Name | Published/researched classification | What still needs confirming |
|---|---|---|---|
| `SW_Item_Cosmetic_Pet_TwistedChicken` | Twisted Chicken Pet | Pre-order reward | Existing entitlement and platform binding |
| `SW_Item_Cosmetic_Pet_Blub` | Blub Pet | Deluxe Edition reward | Deluxe entitlement check |
| `SW_Item_Cosmetic_Pet_BabyNuzzle` | Baby Nuzzle Pet | The Humblers Awaken DLC | DLC feature mount and DLC entitlement |
| `SW_Item_Cosmetic_Pet_SlimeSupreme` | Cheesy Cube Pet | Domino's promotion uses the Cheesy Cube name; community catalogue maps it to this ID | Confirm the game-file mapping and redemption entitlement in-game |

## Hero skin inventory and leads

The normal scanner now detects the `SW_Skin_` prefix when those assets are DataAssets. The manual full-registry audit also searches all registered assets, so it can reveal skins that are not descendants of `DataAsset`.

| Internal ID | Name | Published/researched classification |
|---|---|---|
| `SW_Skin_AlexPreorder` | Adventure Alex | Pre-order reward |
| `SW_Skin_StevePreorder` | Adventure Steve | Pre-order reward |
| `SW_Skin_ValorieDeluxe` | Fancy Valorie | Deluxe Edition |
| `SW_Skin_TankDeluxe` | Fancy Kellen | Deluxe Edition |
| `SW_Skin_HealerDeluxe` | Fancy Flores | Deluxe Edition |
| `SW_Skin_RangerDeluxe` | Fancy Ren | Deluxe Edition |
| `SW_Skin_ClassicAdriene` | Classic Adriene | Free 1.2.2.0 update |
| `SW_Skin_ClassicHal` | Classic Hal | Free 1.2.2.0 update |
| `SW_Skin_ClassicHex` | Classic Hex | Free 1.2.2.0 update |
| `SW_Skin_ClassicValorie` | Classic Valorie | Free 1.2.2.0 update |
| `SW_Skin_Pearl` | Pearl | The Humblers Awaken DLC |
| `SW_Skin_PizzaChef` | Pizza Cook Skin | Community catalogue currently marks requirement unknown |

The official Domino's announcement also names a **Domino's Skin**, but the community catalogue result for `SW_Skin_PizzaChef` calls it **Pizza Cook Skin** and does not establish that they are the same item. Treat the mapping as unknown until the runtime audit or asset metadata confirms it.

The community catalogue also lists several ordinary base-game skins, such as Valorie, Kellen, Flores, Pim and Qamar. This is not a complete list; the full in-game audit should produce the authoritative candidate set for the installed game version.

## Hidden, unused and limited-edition candidates

1. **Pizza Cook (`SW_Skin_PizzaChef`):** the community catalogue shows the asset but says its requirement is unknown. It could be unused, a test asset, or related to a promotion. The name alone cannot settle that.
2. **Special Cape (`SW_Item_Cosmetic_Cape_Special`):** requirement unknown; do not classify it as unused solely because the public source has no acquisition method.
3. **Mojang Cape (`SW_Item_Cosmetic_Cape_Mojang`):** the community catalogue describes it as staff-related. Verify its role before exposing it as a normal reward.
4. **R3 Game Feature assets:** the supplied Nacreous/Snow Golem/Baby Nuzzle files are under the R3 plugin path. The full runtime audit must record whether these assets appear while the game is in the main menu and after entering content that activates the feature.
5. **Domino's reward assets:** Slice Slayer, Cheesy Cube and the Domino's Skin are campaign rewards, not just unused assets. The game files and published campaign announcement should be compared with the in-game Exclusive Content grant.
6. **Property definitions and audio:** the two `SW_Item_Property_Cosmetic_*` assets and the Wwise UI filter sound are supporting assets, not wearable cosmetics.

## What we can responsibly implement

- Discover candidate assets at runtime.
- Categorize them by the actual game asset names and the metadata exposed by the Asset Registry.
- Observe which assets are present before and after the game activates its R3 feature.
- Trace the game’s inventory/collectible presentation and entitlement grant path before changing item availability.
- Preserve the game's purchase, DLC, account and promotion entitlements. This mod should not impersonate account ownership or grant paid DLC/promotional entitlements that the player does not have.

## Runtime audit added to this repository

The Mods page now has two separate actions:

- **Scan cosmetics:** a narrower scan of `DataAsset` and its subclasses. It reports capes, pets, hero skins and other cosmetic-prefixed assets.
- **Full asset audit:** explicitly calls Unreal's `GetAllAssets` and searches every registered asset for `SW_Item_Cosmetic_` and `SW_Skin_` names. It is manual because Unreal's documentation warns that enumerating the entire registry can be slow.

The full audit logs package/object paths with labels `CAPE`, `PET`, `HERO_SKIN`, and `COSMETIC`. After running it in-game, the log can tell us whether R3 assets and the extra skin IDs are actually mounted/registered. The full audit is discovery only; it does not change item ownership.

## Sources

### Official
- [Minecraft Dungeons II Editions, Ownership, and Purchase Support](https://help.minecraft.net/hc/en-us/articles/48779201191437-Minecraft-Dungeons-II-Editions-Ownership-and-Purchase-Support) — Standard/Deluxe contents and platform-specific ownership.
- [Minecraft Dungeons II Pre-Order Guide](https://help.minecraft.net/hc/en-us/articles/48238454569869-Minecraft-Dungeons-II-Pre-Order-Guide) — preorder items and account/platform rules.
- [Minecraft Dungeons II Capes Promos](https://www.minecraft.net/en-us/article/minecraft-dungeons-ii-capes-promos) and [Capes and Cosmetic Rewards support guide](https://help.minecraft.net/hc/en-us/articles/48745057275661-Minecraft-Dungeons-II-Capes-and-Cosmetic-Rewards) — Hero, Snow Golem and promotional cape eligibility.
- [Domino's x Minecraft Dungeons II](https://www.minecraft.net/da-dk/article/dominos-minecraft-dungeons-ii) — Domino's Skin, Slice Slayer Cape and Cheesy Cube Pet campaign.
- [The Humblers Awaken — update 1.2.2.0](https://feedback.minecraft.net/hc/en-us/articles/50772984290445-Minecraft-Dungeons-II-1-2-2-0-The-Humblers-Awaken) — Nacreous Cape, Baby Nuzzle, Pearl Skin and free classic skins.

### Secondary asset catalogue
- [Dungeon Collector — Minecraft Dungeons II collection](https://www.dungeoncollector.co.uk/dungeonsii/?page=search) — useful internal IDs and names. The site itself notes that its information may change or be incorrect; treat it as a lead, not authoritative proof.

### Technical API
- [Unreal Engine: IAssetRegistry::GetAllAssets](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AssetRegistry/IAssetRegistry/GetAllAssets) — full registry enumeration; Epic warns the method may be slow.
- [NeoRune](https://github.com/NeoMakesGames/NeoRune) — runtime Blueprint Loader mod API and C#-to-Blueprint build process.
