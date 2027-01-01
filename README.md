# Minecraft Dungeons II — Unlock All Cosmetics

A Blueprint Loader mod for Minecraft Dungeons II. Its intended feature set is to unlock available capes, hero skins and pets, while also investigating event/limited-edition, hidden and unused cosmetics.

> **Development status: runtime discovery prototype.** The current in-game code scans the live Unreal Asset Registry for cosmetic data assets and reports candidate names. It does **not yet unlock items**. Do not treat a discovered asset as proof that an item is obtainable or safe to expose in the inventory.

## Feature and research status

| Feature | Status |
|---|---|
| Cape discovery | Runtime DataAsset scan plus full-registry audit |
| Hero skin discovery | `SW_Skin_` matching plus full-registry audit |
| Pet discovery | Runtime DataAsset scan plus full-registry audit |
| Event/limited-edition cosmetics | Official reward research started; entitlement mapping still needs runtime verification |
| Hidden/unused cosmetics | Candidate IDs documented; active plugin/asset references still need inspection |
| Cosmetic unlocking | Not implemented; ownership/entitlement flow still needs to be understood |

See [docs/COSMETIC_RESEARCH.md](docs/COSMETIC_RESEARCH.md) for the item-ID research, official reward requirements, R3 plugin questions and next runtime checks.

The goal is to support all five areas. The current prototype is discovery only; ownership/unlock behavior has not been implemented.

## What players need

Players need only:

- Minecraft Dungeons II
- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2)
- This mod

Players do **not** need NeoRune, .NET, Python, FModel, Unreal Engine, the Mod Kit, or Gradle installed. The build toolchain is used by the mod author and GitHub Actions only.

Blueprint Loader loads the mod's `ModActor` when a level loads. The actor performs discovery from inside the running game.

## Runtime discovery

The mod offers two actions in the Mods page:

1. **Scan cosmetics** — class-filtered query of `DataAsset` and its subclasses. It checks `SW_Item_Cosmetic_Cape_`, `SW_Item_Cosmetic_Pet_`, `SW_Skin_` and other `SW_Item_Cosmetic_` prefixes.
2. **Full asset audit** — a manual full-registry query that inspects every registered asset and logs matching package/object paths. Use it when investigating skins and feature-plugin assets that might not inherit from `DataAsset`.

The full audit is manual because Unreal documents that `GetAllAssets` can be slow. It does not modify account ownership, DLC entitlements or promotional rewards.

A matching data asset is only a discovery result. Further work must inspect each asset's properties, references, game-feature/plugin registration and ownership flow before changing what the player can equip. Event/limited-edition and hidden/unused status cannot reliably be inferred from a name alone.

## GitHub Releases

Tagged versions are built and attached to GitHub Releases automatically:

1. Create and push a version tag such as `v0.1.0`.
2. GitHub Actions builds the NeoRune project on a Windows runner.
3. The workflow verifies the three Unreal package files and creates `UnlockAllCosmetics.zip`.
4. The ZIP is attached to the matching GitHub Release.

Open the [Releases page](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases) to download published builds. A release should only be considered a playable unlock mod after the runtime behavior has been tested in-game; CI success alone verifies build/packaging, not that cosmetics unlock correctly.

## Runtime requirements vs. build requirements

### Playing the mod

Only Minecraft Dungeons II and Blueprint Loader are required.

### Building the mod (developers / GitHub Actions only)

- Windows
- [.NET 10 SDK](https://dotnet.microsoft.com/download)
- NeoRune SDK 2.0.0 (restored automatically by the project)

NeoRune compiles C# source into Unreal Blueprint bytecode and packages it as a normal Blueprint Loader mod. It does not run beside the game and is not a player dependency. This project does not use a Java `.jar`.

## Local build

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
├── .github/workflows/
│   ├── release.yml
│   └── validate.yml
├── RuntimeMod/
│   ├── ModActor.cs
│   └── UnlockAllCosmetics.csproj
├── Settings/mod_info.json
├── docs/COSMETIC_RESEARCH.md
├── scripts/
│   ├── build-local.ps1
│   └── validate_mod_info.py
└── tests/
    └── test_runtime_contract.py
```

## Validation

GitHub Actions runs source-contract tests on pushes and pull requests. The Windows build workflow compiles and packages the mod on pushes to `main` and on version tags. This does not replace an in-game test against the target game version and Blueprint Loader.

## Scope

- Intended for offline, personal mod testing.
- Does not include original game assets or executables.
- Does not bypass purchases, DLC access, account ownership or promotional entitlements.
- Back up saves before testing mods and remove the mod if it causes instability.

## Credits

- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2) by Ewan Howell
- [NeoRune](https://github.com/NeoMakesGames/NeoRune) by NeoMakesGames / NeoPlayzGames
- Minecraft Dungeons II is a game by its respective rights holders. This is an independent community project and is not affiliated with or endorsed by them.
