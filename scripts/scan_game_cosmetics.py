#!/usr/bin/env python3
"""Discover cape/pet PrimaryDataAsset package names from the installed game registry.

This is a build-time research tool. It reads the game's cooked AssetRegistry via
the local Dungeons II Mod Kit tools; it does not modify game files or unlock items.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterable

PACKAGE_RE = re.compile(r'^\s*package_name:\s*"([^"]+)"')
ASSET_CLASS_RE = re.compile(r'^\s*asset_class:\s*"([^"]+)"')
COSMETIC_PREFIX = "sw_item_cosmetic_"


def classify_asset_path(path: str) -> str | None:
    """Return the cosmetic category based on the Unreal asset package name."""
    basename = path.replace("\\", "/").rsplit("/", 1)[-1].casefold()
    if basename.startswith(COSMETIC_PREFIX + "cape_"):
        return "cape"
    if basename.startswith(COSMETIC_PREFIX + "pet_"):
        return "pet"
    if basename.startswith(COSMETIC_PREFIX):
        return "other_cosmetic"
    return None


def parse_asset_registry(text: str) -> list[dict[str, str]]:
    """Extract cosmetic package names from retoc's textual AssetRegistry output."""
    found: dict[str, dict[str, str]] = {}
    current_class = ""
    for line in text.splitlines():
        class_match = ASSET_CLASS_RE.match(line)
        if class_match:
            current_class = class_match.group(1)
            continue

        package_match = PACKAGE_RE.match(line)
        if not package_match:
            continue

        package_name = package_match.group(1)
        category = classify_asset_path(package_name)
        if category:
            found[package_name] = {
                "category": category,
                "package_name": package_name,
                "asset_class": current_class,
            }

    return sorted(found.values(), key=lambda item: (item["category"], item["package_name"].casefold()))


def scan_extracted_assets(root: Path) -> list[dict[str, str]]:
    """Scan FModel/UE-extracted .uasset trees when the registry is not being used."""
    if not root.is_dir():
        raise ValueError(f"Asset directory does not exist: {root}")

    found: dict[str, dict[str, str]] = {}
    for file_path in root.rglob("*.uasset"):
        category = classify_asset_path(file_path.name)
        if not category:
            continue
        relative_path = file_path.relative_to(root).as_posix()
        found[relative_path] = {
            "category": category,
            "package_name": relative_path[:-7],
            "asset_class": "",
        }

    return sorted(found.values(), key=lambda item: (item["category"], item["package_name"].casefold()))


def find_game_paks(mod_kit: Path) -> Path:
    settings_file = mod_kit / "Settings" / "game_directory.txt"
    if not settings_file.is_file():
        raise FileNotFoundError(f"Missing Mod Kit setting: {settings_file}")

    for raw_line in settings_file.read_text(encoding="utf-8-sig").splitlines():
        game_dir = raw_line.strip().strip('"')
        if not game_dir or game_dir.startswith("#"):
            continue
        candidates = (
            Path(game_dir) / "Dungeons" / "Content" / "Paks",
            Path(game_dir) / "Content" / "Dungeons" / "Content" / "Paks",
        )
        for candidate in candidates:
            if (candidate / "global.utoc").is_file():
                return candidate

    raise FileNotFoundError(
        "Could not locate global.utoc. Check the game install paths in "
        "the Mod Kit's Settings/game_directory.txt."
    )


def scan_installed_game(mod_kit: Path) -> list[dict[str, str]]:
    if os.name != "nt":
        raise RuntimeError(
            "The Dungeons II Mod Kit tools are Windows-only. "
            "Run this scanner from Windows PowerShell."
        )

    internal = mod_kit / "Internal"
    repak = internal / "repak.exe"
    retoc = internal / "retoc.exe"
    key_file = internal / "aes_key.txt"

    for required in (repak, retoc, key_file):
        if not required.is_file():
            raise FileNotFoundError(f"Required Mod Kit tool/file not found: {required}")

    # Keep the key in process memory only. Never print it or place it in the report.
    aes_key = key_file.read_text(encoding="utf-8-sig").strip()
    if not aes_key:
        raise RuntimeError("The Mod Kit AES-key file is empty.")

    paks_dir = find_game_paks(mod_kit)
    pak_files = sorted(paks_dir.glob("*.pak"))
    if not pak_files:
        raise FileNotFoundError(f"No .pak files found in {paks_dir}")

    with tempfile.TemporaryDirectory(prefix="dungeons2-cosmetic-scan-") as temp_dir:
        registry_path = Path(temp_dir) / "AssetRegistry.bin"
        extraction_errors: list[str] = []
        registry_found = False

        for pak_file in pak_files:
            try:
                with registry_path.open("wb") as output:
                    result = subprocess.run(
                        [str(repak), "-a", aes_key, "get", str(pak_file), "Dungeons/AssetRegistry.bin"],
                        stdout=output,
                        stderr=subprocess.PIPE,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        check=False,
                    )
                if result.returncode == 0 and registry_path.is_file() and registry_path.stat().st_size:
                    registry_found = True
                    break
                error_text = (result.stderr or "").strip()
                extraction_errors.append(f"{pak_file.name}: {error_text or 'AssetRegistry.bin not found'}")
            except OSError as exc:
                extraction_errors.append(f"{pak_file.name}: {exc}")

        if not registry_found:
            details = "; ".join(extraction_errors[-5:])
            raise RuntimeError(
                "Could not extract Dungeons/AssetRegistry.bin from the game's .pak files. "
                + details
            )

        result = subprocess.run(
            [str(retoc), "asset-registry", str(registry_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(
                "retoc could not read AssetRegistry.bin: " + (result.stderr or "").strip()
            )

        return parse_asset_registry(result.stdout)


def make_report(assets: list[dict[str, str]], source: str) -> dict:
    counts = {
        category: sum(1 for item in assets if item["category"] == category)
        for category in ("cape", "pet", "other_cosmetic")
    }
    return {
        "scan_source": source,
        "counts": counts,
        "assets": assets,
        "notes": [
            "This is an automatic asset-name discovery report, not an unlock list.",
            "A PrimaryDataAsset file being present does not prove its cosmetic is complete, selectable, or legitimately obtainable.",
            "The scanner does not edit game files or change unlock state.",
            "The report is generated before packaging; it is not an in-game runtime scanner.",
        ],
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mod-kit-path",
        type=Path,
        default=Path(__file__).resolve().parents[1] / ".tooling" / "Dungeons-II-Mod-Kit",
        help="Local Dungeons II Mod Kit clone (default: .tooling/Dungeons-II-Mod-Kit)",
    )
    parser.add_argument(
        "--asset-directory",
        type=Path,
        help="Optional FModel/exported asset directory; scans its .uasset names instead of the installed game registry",
    )
    parser.add_argument("--output", type=Path, help="Write JSON report to this file (default: stdout)")
    args = parser.parse_args(argv)

    try:
        if args.asset_directory:
            assets = scan_extracted_assets(args.asset_directory)
            source = f"extracted asset directory: {args.asset_directory.resolve()}"
        else:
            assets = scan_installed_game(args.mod_kit_path.resolve())
            source = "installed game's cooked AssetRegistry.bin"

        report_text = json.dumps(make_report(assets, source), indent=2, ensure_ascii=False) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report_text, encoding="utf-8")
            print(f"Found {len(assets)} cosmetic asset candidates.")
            print(f"  Capes: {sum(item['category'] == 'cape' for item in assets)}")
            print(f"  Pets: {sum(item['category'] == 'pet' for item in assets)}")
            print(f"Report: {args.output}")
        else:
            print(report_text, end="")
        return 0
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
