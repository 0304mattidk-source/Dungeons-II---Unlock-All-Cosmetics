"""Build a cosmetic table override from the user's local game."""
import argparse
import offline
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

OUTPUT = "UnlockAllCosmetics_P.pak"
TABLE = re.compile(
    r"Dungeons/(?:Plugins/GameFeatures/(R\d+)/)?Content/Spicewood/Core/DataTables/UFS/"
    r"DT_(R\d+)?(ItemDefinitionCape|ItemDefinitionPet|SkinDefinition)\.json"
)
PREFIX = {"ItemDefinitionCape": "SW.Item.Cosmetic.Cape.",
          "ItemDefinitionPet": "SW.Item.Cosmetic.Pet.", "SkinDefinition": "SW.Skin."}


def patch(data, kind):
    rows = json.loads(data)
    if not isinstance(rows, list):
        raise ValueError("Unexpected table format")
    changed = []
    for row in rows:
        tag = row["TypeTag"]["TagName"]
        if tag == "SW.Item.Cosmetic.Cape.Base":
            continue
        if not tag.startswith(PREFIX[kind]):
            raise ValueError(f"Unexpected type in {kind}: {tag}")
        flags = row["AvailabilityData"]
        if type(flags["bAlwaysAvailable"]) is not bool:
            raise ValueError(f"Unexpected availability for {tag}")
        if not flags["bAlwaysAvailable"]:
            flags["bAlwaysAvailable"] = True
            changed.append(tag)
    # Preserve the original formatting and every unrelated byte.
    result = re.sub(rb'("bAlwaysAvailable"\s*:\s*)false', rb'\g<1>true', data)
    if json.loads(result) != rows:
        # The base cape template or another unrelated flag must stay untouched.
        result = json.dumps(rows, ensure_ascii=False, indent="\t").encode()
    return result, changed


def settings():
    config = Path(os.environ["APPDATA"]) / "FModel/AppSettings.json"
    if not config.is_file():
        raise ValueError("Open the game in FModel and save its settings first.")
    app = json.loads(config.read_text(encoding="utf-8-sig"))
    folder = Path(app["GameDirectory"])
    if folder.suffix.lower() == ".pak":
        folder = folder.parent
    files = list(folder.glob("Dungeons-*.pak"))
    if len(files) != 1:
        raise ValueError("Select the Dungeons II Paks folder in FModel first.")
    return files[0], app["PerDirectory"][app["GameDirectory"]]["AesKeys"]["mainKey"]


def build(tool, source, key, output):
    def run(*args, original=False):
        cmd = [str(tool)]
        if original and key:
            cmd.extend(["-a", key])
        process = subprocess.run(cmd + list(args), capture_output=True)
        if process.returncode:
            raise ValueError(f"repak {args[0]} failed. Check the game version and FModel settings.")
        return process.stdout

    if output.exists():
        raise ValueError(f"Move the previous {output.name} first.")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        root = Path(temp)
        content = root / "content"
        package = root / OUTPUT
        expected = {}
        names = run("list", source, original=True).decode().splitlines()
        for name in names:
            match = TABLE.fullmatch(name)
            if not match or match[1] != match[2]:
                continue
            data = run("get", source, name, original=True)
            result, tags = patch(data, match[3])
            if not tags:
                continue
            path = content / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(result)
            expected[name] = result
            print(name.split("/")[-1], len(tags))
            for tag in tags:
                print("  ", tag)
        if not expected:
            raise ValueError("No compatible cosmetics to change.")
        run("pack", "--version", "V11", content, package)
        if set(run("list", package).decode().splitlines()) != set(expected):
            raise ValueError("Package path verification failed")
        for name, result in expected.items():
            if run("get", package, name) != result:
                raise ValueError(f"Readback failed for {name}")
        package.rename(output)
    print("Verified", output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repak", type=Path, default=Path(sys.executable if getattr(sys, "frozen", False)
                                                         else __file__).with_name("repak.exe"))
    parser.add_argument("--output-dir", type=Path, default=Path.cwd())
    parser.add_argument("--watch", action="store_true", help="Update the installed PAK while this window is open")
    args = parser.parse_args()
    tool = args.repak.resolve()
    source, key = settings()
    # repak can download Oodle when absent. Always stage a verified local pair.
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        offline.verified_copy(tool.with_name(offline.DLL), folder, offline.DLL)
        offline.verified_copy(tool, folder, "repak.exe")
        if args.watch:
            offline.watch(build, folder / "repak.exe", source, key, OUTPUT)
        else:
            build(folder / "repak.exe", source, key, args.output_dir.resolve() / OUTPUT)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("Build failed:", error)
        sys.exit(1)
    finally:
        if getattr(sys, "frozen", False) and sys.stdin.isatty():
            try:
                input("Press Enter to close.")
            except EOFError:
                pass
