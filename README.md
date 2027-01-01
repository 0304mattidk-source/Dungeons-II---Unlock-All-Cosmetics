# Unlock All Cosmetics for Minecraft Dungeons II

[Download UnlockAllCosmetics_P.pak](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases/download/v0.4.1/UnlockAllCosmetics_P.pak) · [All releases](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases)

## Install one file

1. Close Minecraft Dungeons II. If you previously used WatchCosmetics, close its window.
2. Place **UnlockAllCosmetics_P.pak** in `Dungeons/Content/Paks/~mods` under the game installation. Create the folder if needed. Keep only one copy.
3. Launch the game normally and check the cape, pet and skin menus.

No external program, Blueprint Loader, FModel or background scanner is required. If you already installed the v0.4.0 PAK, keep it. The cosmetic settings are identical.

To uninstall, close the game and remove this PAK. Other mods that replace the same tables may conflict.

## What changes

Inspired by [the original Dungeons mod](https://www.curseforge.com/minecraft-dungeons/mods/unlock-all-cosmetics), this PAK overrides six base and R3 configuration tables. It sets bAlwaysAvailable for 9 capes, 4 pets and 8 skins. The 25 already available skins and the base cape template keep their existing settings.

The file is static. It cannot scan future game updates or install missing content. An older override can hide new entries. After game updates, remove the old PAK if needed and check Releases for an updated one.

Package contents have been verified against the inspected WinGDK installation. In-game selection, equipping and persistence remain unverified.

## Development

GitHub Actions runs the tests, builds the PAK with repak 0.2.3 and reads back every entry. Version tags publish a single PAK. Update the JSON overrides and expected inventory in release.py when supporting new game content. The local scanning tools remain in source for development only.
