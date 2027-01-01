"""Offline-only helpers for scanning and replacing the cosmetic override."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

DLL = "oo2core_9_win64.dll"
HASHES = {
    DLL: "6f5d41a7892ea6b2db420f2458dad2f84a63901c9a93ce9497337b16c195f457",
    "repak.exe": "fcd538e5994b9bb833622d425ae346f4e0692f02d4b0025114a559f9b6286022",
}


def verified_copy(path, folder, name):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"Unrecognized local {name}. No download attempted.")
    (folder / name).write_bytes(data)


def running():
    exe = Path(os.environ["SystemRoot"]) / "System32/tasklist.exe"
    tasks = subprocess.check_output([exe, "/FO", "CSV", "/NH"]).lower()
    return any(line.startswith(b'"dungeons') for line in tasks.splitlines())


def stamp(path):
    stat = path.stat()
    return stat.st_size, stat.st_mtime_ns


def install(build, tool, source, key, target, busy=running):
    if busy():
        return False
    before = stamp(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent.parent) as temp:
        candidate = Path(temp) / "verified.tmp"
        build(tool, source, key, candidate)
        if busy() or stamp(source) != before:
            return False
        if target.exists():
            backup = target.with_suffix(".pak.bak")
            saved = Path(temp) / "backup.tmp"
            shutil.copyfile(target, saved)
            saved.replace(backup)
        candidate.replace(target)
    return True


def watch(build, tool, source, key, filename):
    target = source.parent / "~mods" / filename
    print("Watching", source, flush=True)
    print("Close this window to stop. Waiting for the game to close and files to settle.")
    previous = current = None
    while True:
        try:
            observed = stamp(source)
            if observed == previous and (observed != current or not target.exists()):
                if install(build, tool, source, key, target):
                    current = observed
                    print("Ready. Watching for updates:", target, flush=True)
            previous = observed
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
            print("Scan postponed:", error, flush=True)
            previous = None
        time.sleep(10)
