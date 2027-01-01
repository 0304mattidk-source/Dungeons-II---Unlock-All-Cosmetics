#!/usr/bin/env python3
"""Validate the mod metadata consumed by the Dungeons II Mod Kit."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

METADATA_PATH = Path(__file__).resolve().parents[1] / "Settings" / "mod_info.json"
VALID_ID = re.compile(r"^[A-Za-z0-9_-]+$")
VALID_VERSION = re.compile(r"^\d+\.\d+(?:\.\d+)?(?:[-+][0-9A-Za-z.-]+)?$")


def fail(message: str) -> int:
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def main() -> int:
    if not METADATA_PATH.is_file():
        return fail(f"Missing metadata file: {METADATA_PATH}")

    try:
        metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return fail(f"Could not read valid UTF-8 JSON: {exc}")

    if not isinstance(metadata, dict):
        return fail("The metadata root must be a JSON object.")

    for field in ("id", "name", "version", "author", "description"):
        value = metadata.get(field)
        if not isinstance(value, str) or not value.strip():
            return fail(f'"{field}" must be a non-empty string.')

    if not VALID_ID.fullmatch(metadata["id"]):
        return fail('"id" may contain only letters, numbers, underscores, and hyphens.')

    if not VALID_VERSION.fullmatch(metadata["version"]):
        return fail('"version" must look like 0.1, 0.1.0, or 0.1.0-beta.1.')

    author_url = metadata.get("author_url", "")
    if author_url and (
        not isinstance(author_url, str)
        or not author_url.startswith(("https://", "http://"))
    ):
        return fail('"author_url" must be an HTTP(S) URL when provided.')

    print(
        "Metadata OK: "
        f'{metadata["name"]} ({metadata["id"]}) v{metadata["version"]}'
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
