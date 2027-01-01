#!/usr/bin/env python3
"""Read-only heuristic scan for cosmetic-related names in an asset directory."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable

KEYWORDS = ("cape", "cosmetic", "pet", "skin", "hero", "outfit", "appearance")
TEXTLIKE_SUFFIXES = {".uasset", ".uexp", ".json", ".ini", ".locres", ".txt", ".xml"}
ASCII_TOKEN = re.compile(rb"[A-Za-z][A-Za-z0-9_./:-]{2,119}")
UTF16_TOKEN = re.compile(rb"(?:[A-Za-z0-9_./:-]\x00){3,120}")


def matching_keywords(value: str) -> list[str]:
    lowered = value.casefold()
    return [word for word in KEYWORDS if word in lowered]


def candidate_tokens(data: bytes) -> set[str]:
    """Extract simple printable name-like strings; this is not a UE asset parser."""
    found: set[str] = set()
    for match in ASCII_TOKEN.finditer(data):
        try:
            token = match.group().decode("ascii")
        except UnicodeDecodeError:
            continue
        if matching_keywords(token):
            found.add(token)

    for match in UTF16_TOKEN.finditer(data):
        try:
            token = match.group()[::2].decode("ascii")
        except UnicodeDecodeError:
            continue
        if matching_keywords(token):
            found.add(token)

    return found


def scan_directory(root: Path, max_file_bytes: int) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")

    files_scanned = 0
    oversized_skipped = 0
    results: list[dict] = []

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue

        relative = path.relative_to(root).as_posix()
        path_terms = matching_keywords(relative)
        embedded: set[str] = set()

        if path.suffix.casefold() in TEXTLIKE_SUFFIXES:
            try:
                size = path.stat().st_size
                if size > max_file_bytes:
                    oversized_skipped += 1
                    continue
                embedded = candidate_tokens(path.read_bytes())
                files_scanned += 1
            except OSError as exc:
                results.append({"path": relative, "error": str(exc)})
                continue

        if path_terms or embedded:
            results.append(
                {
                    "path": relative,
                    "path_terms": path_terms,
                    "embedded_candidates": sorted(embedded)[:100],
                }
            )

    return {
        "scan_type": "filename-and-printable-string heuristic",
        "root": str(root),
        "files_scanned": files_scanned,
        "oversized_files_skipped": oversized_skipped,
        "matches": results,
        "limitations": [
            "This does not parse Unreal package structures.",
            "Compressed, encrypted, or otherwise encoded references may not be found.",
            "A matching name does not prove a cosmetic is implemented or unlockable.",
            "No files are modified.",
        ],
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset_directory", type=Path, help="Directory of assets already available for inspection")
    parser.add_argument("--output", type=Path, help="Write JSON results to this path instead of stdout")
    parser.add_argument("--max-file-mb", type=int, default=32, help="Skip individual files larger than this (default: 32)")
    args = parser.parse_args(argv)

    if args.max_file_mb < 1:
        parser.error("--max-file-mb must be at least 1")

    try:
        report = scan_directory(args.asset_directory, args.max_file_mb * 1024 * 1024)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print(f"ERROR: could not write report: {exc}", file=sys.stderr)
            return 1
        print(f"Wrote {len(report['matches'])} matching file records to {args.output}")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
