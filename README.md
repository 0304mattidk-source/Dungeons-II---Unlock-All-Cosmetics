# Minecraft Dungeons II — Unlock All Cosmetics

A work-in-progress Minecraft Dungeons II mod project exploring whether cosmetics that are present in the game data but not normally obtainable can be made selectable.

> **Status: early development.** This repository currently contains project metadata and validation only. It does not contain a working cosmetic-unlock implementation or a playable release yet.

## Project goals

- Research how Minecraft Dungeons II stores and unlocks capes, hero skins, pets, and other cosmetics.
- Identify which cosmetics are supported by the shipped game data.
- Make eligible, already-supported cosmetics selectable where technically possible.
- Keep the mod compatible with the current Blueprint Loader / Dungeons II Mod Kit workflow.

There is no guarantee that every unreleased, removed, or unused cosmetic can be enabled. A file existing in the game does not necessarily mean its content or unlock logic is complete.

## Mod format

Minecraft Dungeons II uses Unreal Engine mod packages. A packaged mod consists of matching files:

- `.pak`
- `.utoc`
- `.ucas`

The release is distributed as a ZIP containing the mod folder for the game's `~mods` directory. **A Java `.jar` is not the correct format for this project, so Gradle is not used.**

## Build requirements

The community [Dungeons II Mod Kit](https://github.com/Dokucraft/Dungeons-II-Mod-Kit) documents the current workflow. Its tools run on Windows and require:

- Unreal Engine **5.6.1**
- Python 3.12+ only for the optional texture-export tool
- A PC copy of Minecraft Dungeons II for testing

The Mod Kit provides the cooking and packaging scripts. The project will use those scripts rather than trying to convert a Java JAR into an Unreal package.

## Repository layout

```text
.
├── .github/
│   └── workflows/
│       └── validate.yml
├── Settings/
│   └── mod_info.json
├── scripts/
│   └── validate_mod_info.py
└── README.md
```

As implementation begins, Unreal source assets and any loose game-data overrides will be added in the locations expected by the Mod Kit.

## GitHub Actions

The current workflow validates `Settings/mod_info.json` on pushes and pull requests. It is **not** a game build and does not create a downloadable mod yet.

A real package build needs the Mod Kit tools and Unreal Engine 5.6.1. We can add an automated package/release workflow once the Unreal project and mod assets are in this repository and a suitable Windows build runner is available.

## Safety and scope

- The mod is intended for personal, offline testing.
- Do not use it to bypass purchases or entitlements for paid content.
- This repository will not distribute the game's original assets or executable files.
- Back up saves before testing mods, and remove the mod if it causes instability.

## Credits and references

- [Dungeons II Mod Kit](https://github.com/Dokucraft/Dungeons-II-Mod-Kit)
- [Blueprint Loader](https://www.nexusmods.com/minecraftdungeons2/mods/2)

Minecraft Dungeons II is a game by Mojang Studios / Double Eleven. This is an independent community project and is not affiliated with or endorsed by them.
