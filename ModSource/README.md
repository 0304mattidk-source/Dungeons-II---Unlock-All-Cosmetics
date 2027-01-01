# Mod source files

Place only files that belong to this mod in these folders:

- `Dungeons/`: loose data overrides such as JSON, INI, or localization files, preserving the game's relative path.
- `Textures/`: replacement images, preserving the exact original asset path.
- `Precooked/`: cooked Unreal assets that are already ready to package.

The local build script mirrors these folders into a dedicated copy of the upstream Dungeons II Mod Kit. It does not include the game's original archives or files automatically.

Do not add `.gitkeep` files to a release; they are ignored during staging.
