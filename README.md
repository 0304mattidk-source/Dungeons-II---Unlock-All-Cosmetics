# Unlock All Cosmetics for Minecraft Dungeons II

[Download the Mods menu edition](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases/download/v0.5.1/UnlockAllCosmetics-Mods.zip) · [All releases](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases)

## Mods menu and manual scan

1. Close the game and any previous watcher. Keep Blueprint Loader 2.x installed.
2. Remove the old standalone UnlockAllCosmetics_P.pak from ~mods. Extract UnlockAllCosmetics-Mods.zip into Dungeons/Content/Paks/~mods. Keep the .pak, .ucas and .utoc together in the UnlockAllCosmetics subfolder.
3. Restart the game and enter camp. Open Settings → Mods → Unlock All Cosmetics → gear → **Scan cosmetics**.

The scan runs only when pressed. In camp it counts registered cosmetics and player 1's cape inventory entries separately. It also queries available tags using both SW.Item.Cosmetic.Cape and SW.Item.Property.Cosmetic.Cape. These are diagnostic counts. A zero may mean the query type is unsupported. In menus without a pawn it reports assets only.

The scan does not grant items. The six table overrides alone have been observed to leave the Collectibles screen showing only owned capes. To fully disable them remove the mod folder with the game closed.

## Alternative standalone PAK

Choose just one edition. The separate UnlockAllCosmetics_P.pak has the same six data tables without the Mods menu. Place it directly in ~mods. No loader required.

## What changes

Inspired by [the original Dungeons mod](https://www.curseforge.com/minecraft-dungeons/mods/unlock-all-cosmetics), this PAK overrides six base and R3 configuration tables. It sets bAlwaysAvailable for 9 capes, 4 pets and 8 skins. The 25 already available skins and the base cape template keep their existing settings.

The file is static. It cannot scan future game updates or install missing content. An older override can hide new entries. After game updates, remove the old PAK if needed and check Releases for an updated one.

Package contents have been verified against the inspected WinGDK installation. In-game selection, equipping and persistence remain unverified.

## Development

GitHub Actions runs the tests, builds the PAK with repak 0.2.3 and reads back every entry. Version tags publish both editions. The menu edition uses NeoRune.Sdk 2.0.0 and .NET 10. Run python release.py, dotnet build RuntimeMod -c Release and python menu_package.py in that order. Update the JSON overrides and expected inventory in release.py when supporting new game content. The local scanning tools remain in source for development only.
