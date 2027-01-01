# Minecraft Dungeons II — Unlock All Cosmetics

A work-in-progress mod project investigating whether cosmetics supported by the game but not normally obtainable can be made selectable.

> **Development status: research/scaffolding.** No cosmetic-unlock patch or playable release exists yet. The repository currently validates metadata and includes a local build wrapper plus a read-only asset-reference scanner.

## Goals

- Inventory cape, hero-skin, pet, and other cosmetic references in game assets.
- Distinguish files and references that exist from cosmetics that are actually implemented and selectable.
- Test safe, reversible changes to supported cosmetic data.
- Package a mod for Blueprint Loader / the Minecraft Dungeons II Mod Kit workflow.

There is no guarantee every unreleased, removed, or unused cosmetic can be enabled. A file existing in the game does not prove that its content or unlock logic is complete.

## Correct mod format

Minecraft Dungeons II uses Unreal Engine mod packages. A packaged mod contains matching:

- `.pak`
- `.utoc`
- `.ucas`

The Mod Kit's release script wraps these files in a ZIP for the game's `~mods` folder. **A Java `.jar` is not the correct format for this project, so Gradle is not used.**

## Requirements for a local game build

The community [Dungeons II Mod Kit](https://github.com/Dokucraft/Dungeons-II-Mod-Kit) documents the packaging workflow. Its README currently specifies:

- Windows
- Unreal Engine **5.6.1**
- A local Minecraft Dungeons II installation

Python 3.12+ is only required by the Mod Kit's optional texture-export tool.

The Mod Kit repository does not currently declare a license in its GitHub metadata. This project therefore does not vendor or redistribute its files. Download it from the upstream repository yourself, review its terms, and keep it outside this repository.

### Set up the Mod Kit

From the root of this repository, run:

```powershell
git clone https://github.com/Dokucraft/Dungeons-II-Mod-Kit.git .tooling/Dungeons-II-Mod-Kit
```

For reproducible setup, the Mod Kit revision reviewed for this project is:

```text
c6bf6487f47130b81757086e14ac614627605e40
```

You can check out that revision with:

```powershell
git -C .tooling/Dungeons-II-Mod-Kit fetch origin c6bf6487f47130b81757086e14ac614627605e40
git -C .tooling/Dungeons-II-Mod-Kit checkout --detach c6bf6487f47130b81757086e14ac614627605e40
```

Open the Mod Kit's `Settings/game_directory.txt` and `Settings/editor_directory.txt` and configure them for your PC. The Mod Kit README explains the expected paths.

### Build locally

After adding actual mod source files (see below), run:

```powershell
pwsh -File .\scripts\build-local.ps1
```

Or provide a different local Mod Kit path:

```powershell
pwsh -File .\scripts\build-local.ps1 -ModKitPath "D:\Modding\Dungeons-II-Mod-Kit"
```

The script verifies the Mod Kit, copies this project's metadata and source folders into its dedicated working copy, then runs the upstream cooking and release-packaging scripts. It deliberately stops when there is no mod content, so an empty project is not advertised as a working mod.

**Use a dedicated copy of the Mod Kit for this project.** The build wrapper mirrors the three project-owned source folders into the Mod Kit's `Dungeons`, `Textures`, and `Precooked` folders.

## Source layout

```text
.
├── .github/workflows/validate.yml
├── ModSource/
│   ├── Dungeons/       # Loose game-data overrides, preserving game-relative paths
│   ├── Precooked/      # Already-cooked Unreal assets, only when needed
│   └── Textures/       # Replacement textures, preserving original paths
├── Settings/mod_info.json
├── scripts/
│   ├── audit_cosmetics.py
│   ├── build-local.ps1
│   └── validate_mod_info.py
└── tests/
```

Do not commit the game's original archives, executables, extracted proprietary assets, encryption keys, or personal installation paths.

## Automatic in-game asset discovery

The project now includes `scripts/scan_game_cosmetics.py`. It can inspect the installed game's cooked Asset Registry automatically using the local Mod Kit's `repak.exe` and `retoc.exe` tools. It looks for package names beginning with:

- `SW_Item_Cosmetic_Cape_`
- `SW_Item_Cosmetic_Pet_`
- `SW_Item_Cosmetic_` (other cosmetic candidates)

Run it on Windows after configuring the Mod Kit's `Settings/game_directory.txt`:

```powershell
python scripts/scan_game_cosmetics.py --mod-kit-path ".tooling\Dungeons-II-Mod-Kit" --output cosmetic-audit.json
```

You can also scan an FModel-exported directory:

```powershell
python scripts/scan_game_cosmetics.py --asset-directory "D:\FModel\Output" --output cosmetic-audit.json
```

The scanner only reads the cooked Asset Registry or exported filenames. It does not modify the game. The name match is a discovery hint, not proof that an item is complete or can be unlocked.

This is an automatic **pre-build scan**, not yet a live scan running inside the game. Runtime discovery would require a tested Unreal Blueprint/native implementation using the game's mounted Asset Registry / Asset Manager. The actual unlock behavior still has to be researched and implemented separately.

## Cosmetic reference audit

The scanner is a **read-only heuristic**, not an unlocker. Point it at a folder of assets you have already made available for inspection:

```powershell
python scripts/audit_cosmetics.py "D:\GameResearch\ExtractedAssets" --output cosmetic-audit.json
```

It checks candidate file names and simple ASCII/UTF-16 strings in selected asset formats for terms such as `cape`, `cosmetic`, `pet`, `skin`, and `hero`. It does not unpack game archives, decrypt files, edit assets, or prove that a cosmetic can be enabled. Results must be inspected manually.

## GitHub Actions

The workflow validates `Settings/mod_info.json` and runs the Python unit tests on pushes and pull requests. It does not build the Unreal mod: a real package build requires the local game files and Unreal Engine 5.6.1.

## Scope and safety

- Intended for personal, offline testing.
- Does not provide paid content or bypass purchases/entitlements.
- Does not distribute original game assets.
- Back up saves before testing mods and remove the mod if it causes instability.

## Credits

- [Dungeons II Mod Kit](https://github.com/Dokucraft/Dungeons-II-Mod-Kit)
- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2)

Minecraft Dungeons II is a game by its respective rights holders. This is an independent community project and is not affiliated with or endorsed by them.
