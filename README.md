# Minecraft Dungeons II — Unlock All Cosmetics

A Blueprint Loader mod for Minecraft Dungeons II. The intended feature set is to unlock available capes, hero skins and pets, while also investigating event/limited-edition, hidden and unused cosmetics.

> **Development status: runtime discovery prototype.** The current in-game code scans the live Unreal Asset Registry for cosmetic data assets and reports candidate names. It does **not yet unlock items**. Do not treat a discovered asset as proof that an item is obtainable or safe to expose in the inventory.

## Planned features and current status

| Feature | Status |
|---|---|
| Unlock all available capes | Planned; cape discovery prototype exists |
| Unlock all available hero skins | Planned; broad cosmetic discovery exists, skin classification needs verification |
| Unlock pets | Planned; pet discovery prototype exists |
| Investigate event and limited-edition cosmetics | Research required; inspect asset metadata and entitlement/event rules |
| Investigate hidden and unused cosmetics | Research required; distinguish intentionally hidden, deprecated, incomplete and unused assets |

The goal is to support all five areas. The current prototype is discovery only; ownership/unlock behavior has not been implemented.

## What players need

Players need only:

- Minecraft Dungeons II
- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2)
- This mod

Players do **not** need NeoRune, .NET, Python, FModel, Unreal Engine, the Mod Kit, or Gradle installed. The build toolchain is used by the mod author and GitHub Actions only.

Blueprint Loader loads the mod's `ModActor` when a level loads. The actor performs discovery from inside the running game.

## Runtime discovery

The mod uses Unreal's runtime Asset Registry through the API available to Blueprint Loader mods:

1. At level start, `ModActor` obtains the game's Asset Registry.
2. It queries `DataAsset` and its subclasses using `GetAssetsByClass`.
3. It filters names beginning with `SW_Item_Cosmetic_`, then identifies known cape and pet prefixes.
4. It records asset package paths and names in the mod log and shows discovery counts in a game toast.
5. The Mods page has a **Scan cosmetics again** button.

The query is not based on a hardcoded list of capes. It reads the live registry, so new matching cosmetic assets can be discovered after a game update without editing a fixed item list.

A matching data asset is only a discovery result. Further work must inspect each asset's properties, references, game-feature/plugin registration and ownership flow before changing what the player can equip. Event/limited-edition and hidden/unused status cannot reliably be inferred from a name alone.

## GitHub Releases

Tagged versions are built and attached to GitHub Releases automatically:

1. Create and push a version tag such as `v0.1.0`.
2. GitHub Actions builds the NeoRune project on a Windows runner.
3. The workflow verifies the three Unreal package files and creates `UnlockAllCosmetics.zip`.
4. The ZIP is attached to the matching GitHub Release.

Open the [Releases page](https://github.com/0304mattidk-source/Dungeons-II---Unlock-All-Cosmetics/releases) to download published builds. A release should only be considered a playable unlock mod after the runtime behavior has been tested in-game; CI success alone verifies packaging, not that cosmetics unlock correctly.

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
├── scripts/
│   ├── build-local.ps1
│   └── validate_mod_info.py
└── tests/
    └── test_runtime_contract.py
```

## Validation

GitHub Actions validates metadata and the runtime-scan source contract on pushes and pull requests. The release workflow builds the mod on Windows when a version tag is pushed and attaches the package to GitHub Releases. CI does not replace an in-game test against the target game version and Blueprint Loader.

## Scope

- Intended for offline, personal mod testing.
- Does not include original game assets or executables.
- Does not bypass purchases or entitlements for paid content.
- Back up saves before testing mods and remove the mod if it causes instability.

## Credits

- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2) by Ewan Howell
- [NeoRune](https://github.com/NeoMakesGames/NeoRune) by NeoMakesGames / NeoPlayzGames
- Minecraft Dungeons II is a game by its respective rights holders. This is an independent community project and is not affiliated with or endorsed by them.
