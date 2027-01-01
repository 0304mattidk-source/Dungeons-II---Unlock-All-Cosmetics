# Unlock All Cosmetics for Minecraft Dungeons II

Experimental local mod for Windows x64, inspired by [the original Dungeons mod](https://www.curseforge.com/minecraft-dungeons/mods/unlock-all-cosmetics). Replaces the earlier registry scanner. No Blueprint Loader required.

## Direct installation

Download **UnlockAllCosmetics_P.pak** from [Releases](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases). Close the game and put the file in `Dungeons/Content/Paks/~mods`. Create the folder if needed. No FModel or ZIP required for this option.

**After game updates** the installed PAK stays unchanged. It can hide new entries in tables it replaces. Remove the old PAK and either download an updated one or reuse the optional Windows builder below. It scans the current base and numbered feature tables on each run. New table formats or categories may require a builder update.

## Automatic offline scanning on Windows

Extract the Windows ZIP once. Use an existing FModel configuration for Dungeons II. Place your local oo2core_9_win64.dll from a previous repak 0.2.3 installation next to repak.exe. The scanner checks both files against pinned SHA-256 hashes and stops if either is missing or different. No network connection is needed for scanning.

Run **WatchCosmetics.cmd** and leave the window open. It waits until Dungeons II closes and the main archive size and timestamp are stable for ten seconds. It scans once at startup and again after archive changes. Wait for "Ready" before launching the game. Closing the window stops monitoring. There is no startup service.

The watcher updates only `Paks/~mods/UnlockAllCosmetics_P.pak` and saves the previous file as `UnlockAllCosmetics_P.pak.bak`. Keep just one copy of this mod. Stop the watcher before uninstalling. A failed scan leaves the installed file in place. If the game changes its archive layout, remove the old override until compatibility is confirmed.

## Optional local rebuild

1. Open your Dungeons II Paks folder in FModel. Confirm that the game archive loads and its tables are readable. Leave this folder selected and close FModel to save settings.
2. With the same local DLL in place, extract the entire [release ZIP](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases) to a writable folder and run BuildCosmetics.exe. Keep repak.exe next to it.
3. After verification, close the game and copy **UnlockAllCosmetics_P.pak** to `Dungeons/Content/Paks/~mods` under the game installation. Create ~mods if needed.
4. Launch the game and check the cape, pet and hero selection screens. Equip an item, change levels and check whether it stays equipped. Test offline first.

Remove the mod PAK with the game closed to uninstall. Rebuild after game updates. Move the old output before rebuilding. Other mods replacing the same tables may conflict.

## Scope

The builder reads a single Dungeons-*.pak using the active FModel configuration. It passes the configured archive key to a local repak process as a command-line argument. Use a trusted machine. The builder does not upload settings or include keys in its output. [repak](https://github.com/trumank/repak) runs with a pre-verified local Oodle dependency.

On the inspected WinGDK installation, six base and R3 tables contained 9 capes, 4 pets and 8 skins marked unavailable. The mod sets AvailabilityData.bAlwaysAvailable to true for those rows. It preserves the BaseCape template, already available skins, product references and unrelated fields. It does not write to account data, save files or the original archive. It cannot install missing content or guarantee server acceptance.

The package was read back and checked locally. Equipping, persistence and multiplayer behavior have not been verified in game.

## Development

Place repak 0.2.3 beside builder.py. Run `python -m unittest -v` for synthetic tests or `python builder.py` to build locally with FModel configured. Tagging v* runs the Windows tests and packages the builder for a GitHub prerelease. GitHub Actions runs release.py to pack and verify the six JSON overrides in overrides/. Refresh those files and review the expected inventory before tagging a new snapshot. The archive contains configuration and asset references only. The local builder never uploads its output.
