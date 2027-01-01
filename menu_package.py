from pathlib import Path
import json
import re
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

tool = Path("repak.exe").resolve()
stem = "UnlockAllCosmetics_P"
sdk = Path("RuntimeMod/bin/NeoRune/Pak")
menu = sdk / (stem + ".pak")
base = Path(stem + ".pak")


def read(pak):
    names = subprocess.check_output([tool, "list", pak]).decode().splitlines()
    return {name: subprocess.check_output([tool, "get", pak, name]) for name in names}


tables = read(base)
markers = read(menu)
if set(markers) != {f"Dungeons/Content/Mods/UnlockAllCosmetics/{x}.uasset" for x in ("ModActor", "ModInfo")}:
    raise ValueError("Unexpected NeoRune menu files")
tags = {r["TypeTag"]["TagName"].lower().replace(".", "_") for data in tables.values()
        for r in json.loads(data) if r["Name"] != "BaseCape"}
source = Path("RuntimeMod/ModActor.cs").read_text()
if tags != set(re.findall(r'name == "([^"]+)"', source)):
    raise ValueError("Refresh Known() to match the release tables")
if "ReceiveBeginPlay" in source or "Timer." in source or source.count("ModSetting.EventButton") != 1:
    raise ValueError("Expected one manual scan button")
ucas = (sdk / (stem + ".ucas")).read_bytes()
for token in (b"Scan cosmetics", b"OnButtonPressed", b"GetAssetsByClass", b"GetAvailableCosmeticOfType", b"GetInventoryItems", b"Unlock All Cosmetics"):
    if token not in ucas:
        raise ValueError(f"Missing scanner metadata: {token}")
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    content = root / "content"
    entries = tables | markers
    for name, data in entries.items():
        path = content / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    merged = root / base.name
    subprocess.run([tool, "pack", "--version", "V11", content, merged], check=True)
    if read(merged) != entries:
        raise ValueError("Merged PAK readback failed")
    with ZipFile("UnlockAllCosmetics-Mods.zip", "w", ZIP_DEFLATED) as out:
        for path in [merged, sdk / (stem + ".utoc"), sdk / (stem + ".ucas")]:
            if not path.stat().st_size:
                raise ValueError("Empty file")
            out.write(path, "UnlockAllCosmetics/" + path.name)
print("Verified manual menu package and", len(tags), "known cosmetics")
