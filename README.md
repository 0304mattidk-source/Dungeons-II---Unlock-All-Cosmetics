# Minecraft Dungeons II — Unlock All Cosmetics

A Blueprint Loader mod for Minecraft Dungeons II. Its goal is to discover cosmetic data assets at **game runtime** and, after the game's cosmetic ownership flow is understood, make supported cosmetics selectable.

> **Development status: runtime discovery prototype.** The current code scans the live Unreal Asset Registry for cape, pet, and other cosmetic PrimaryDataAssets. It reports discoveries in the in-game toast and mod log. It does **not** unlock cosmetics yet.

## What players need

Players need only:

- Minecraft Dungeons II
- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2)
- This mod

Players do **not** need NeoRune, .NET, Python, FModel, Unreal Engine, the Mod Kit, or Gradle installed. The build toolchain is used by the mod author only.

Blueprint Loader loads the mod's `ModActor` when a level loads. The actor performs the scan from inside the running game.

## Runtime scanning

The mod uses Unreal's runtime Asset Registry through the API available to Blueprint Loader mods:

1. At level start, `ModActor` obtains the game's Asset Registry.
2. It queries `DataAsset` and its subclasses using `GetAssetsByClass`.
3. It filters asset names beginning with:
   - `SW_Item_Cosmetic_Cape_`
   - `SW_Item_Cosmetic_Pet_`
   - `SW_Item_Cosmetic_` (other cosmetic data)
4. It records each asset's package path and name, logs the results, and shows the counts in a game toast.
5. The Mods page also has a **Scan cosmetics again** button.

The query is not based on a hardcoded list of capes. It reads the live registry, so newly added cosmetics can be found after a game update without editing the source list.

A matching data asset is only a discovery result. It does not prove that the cosmetic is complete, available to the player, or unlockable. The unlock behavior is a separate development step.

## Runtime requirements vs. build requirements

### Playing the mod

Only Minecraft Dungeons II and Blueprint Loader are required.

### Building the mod (developers only)

- Windows
- [.NET 10 SDK](https://dotnet.microsoft.com/download)
- Minecraft Dungeons II installed locally
- NeoRune SDK 2.0.0 (restored automatically by the project)

NeoRune compiles the C# source into Unreal Blueprint bytecode and packages it as a normal Blueprint Loader mod. It does not run beside the game and is not a player dependency. This project does not use a Java `.jar`.

## Build

Close the game before packaging, then run in PowerShell from the repository root:

```powershell
pwsh -File .\scripts\build-local.ps1
```

The build produces:

```text
Release/
└── UnlockAllCosmetics.zip
    └── UnlockAllCosmetics/
        ├── UnlockAllCosmetics_P.pak
        ├── UnlockAllCosmetics_P.utoc
        └── UnlockAllCosmetics_P.ucas
```

Install by extracting the `UnlockAllCosmetics` folder into the game's `Dungeons/Content/Paks/~mods` folder, alongside the `BlueprintLoader` folder. All three package files are required.

## Repository layout

```text
.
├── .github/workflows/validate.yml
├── RuntimeMod/
│   ├── ModActor.cs
│   └── UnlockAllCosmetics.csproj
├── Settings/mod_info.json
├── scripts/
│   ├── build-local.ps1
│   └── validate_mod_info.py
└── tests/
    └── test_runtime_contract.py
```

## Validation

GitHub Actions checks the metadata and the runtime-scan source contract. The workflow does not claim that a game build has passed. A final in-game test is required because the mod must be tested against the locally installed game and Blueprint Loader.

## Scope

- Intended for offline, personal mod testing.
- Does not include original game assets or executables.
- Does not bypass purchases or entitlements for paid content.
- Back up saves before testing mods and remove the mod if it causes instability.

## Credits

- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2) by Ewan Howell
- [NeoRune](https://github.com/NeoMakesGames/NeoRune) by NeoMakesGames / NeoPlayzGames
- Minecraft Dungeons II is a game by its respective rights holders. This is an independent community project and is not affiliated with or endorsed by them.
