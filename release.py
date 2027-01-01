"""Pack only the versioned cosmetic configuration and verify the resulting archive."""
import json
from pathlib import Path
import subprocess

from builder import OUTPUT, TABLE, patch


def package():
    tool = Path("repak.exe").resolve()
    root = Path("overrides")
    tables = {}
    counts = {}
    for path in root.rglob("*"):
        if path.is_dir():
            continue
        name = path.relative_to(root).as_posix()
        match = TABLE.fullmatch(name)
        if not match or match[1] != match[2]:
            raise ValueError(f"Unexpected override: {name}")
        data = path.read_bytes()
        _, pending = patch(data, match[3])
        if pending:
            raise ValueError(f"Unavailable cosmetics: {pending}")
        for row in json.loads(data):
            if row["TypeTag"]["TagName"] != "SW.Item.Cosmetic.Cape.Base":
                counts[match[3]] = counts.get(match[3], 0) + 1
        tables[name] = data
    if len(tables) != 6 or counts != {"ItemDefinitionCape": 9, "ItemDefinitionPet": 4,
                                      "SkinDefinition": 33}:
        raise ValueError(f"Review the release inventory: {counts}")
    subprocess.run([tool, "pack", "--version", "V11", root, OUTPUT], check=True)
    names = subprocess.check_output([tool, "list", OUTPUT]).decode().splitlines()
    if sorted(names) != sorted(tables):
        raise ValueError("Unexpected archive contents")
    for name in names:
        if subprocess.check_output([tool, "get", OUTPUT, name]) != tables[name]:
            raise ValueError(f"Readback failed for {name}")
    print("Verified", OUTPUT, counts)


if __name__ == "__main__":
    package()
