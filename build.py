#!/usr/bin/env python3
"""Validate modrinth.index.json and build FriendsMC-26.3-client.mrpack from it.

    python3 build.py            validate + build
    python3 build.py --check    also confirm every download URL is still live

An .mrpack is just a zip holding modrinth.index.json. It is built
deterministically (same index -> same bytes), so rebuilding an unchanged
pack never produces a "new" file people would re-download.
"""
import json
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "modrinth.index.json"
PACK = ROOT / "FriendsMC-26.3-client.mrpack"
HEX = {"sha1": 40, "sha512": 128}
LOADERS = ("fabric-loader", "forge", "neoforged", "quilt-loader")


def validate(index):
    """Return a list of problems.

    Mirrors what PineconeMC/Prism need in order to import the pack or update
    an existing instance from it.
    """
    problems = []
    if index.get("formatVersion") != 1:
        problems.append("formatVersion must be 1")
    if index.get("game") != "minecraft":
        problems.append("game must be 'minecraft'")
    for key in ("versionId", "name"):
        if not index.get(key):
            problems.append(f"{key} must not be empty")
    deps = index.get("dependencies") or {}
    if not deps.get("minecraft"):
        problems.append("dependencies.minecraft must be set")
    if not any(deps.get(loader) for loader in LOADERS):
        problems.append("dependencies must set a mod loader")

    seen = set()
    for entry in index.get("files") or []:
        path = entry.get("path", "")
        prefix = f"files[{path}]: "
        parts = path.replace("\\", "/").split("/")
        if not path or path.startswith("/") or ".." in parts:
            problems.append(prefix + "path must be a safe relative path")
        if path in seen:
            problems.append(prefix + "duplicate path")
        seen.add(path)
        hashes = entry.get("hashes") or {}
        for algo, length in HEX.items():
            if not re.fullmatch(r"[0-9a-f]{%d}" % length, hashes.get(algo, "")):
                problems.append(prefix + f"hashes.{algo} missing or malformed")
        downloads = entry.get("downloads") or []
        # The launcher refuses to import a file that has no download link.
        if not downloads:
            problems.append(prefix + "downloads must not be empty")
        for url in downloads:
            if not url.startswith("https://"):
                problems.append(prefix + f"download is not https: {url}")
    return problems


def check_downloads(files):
    """HEAD every download URL; return (path, url, reason) for unreachable ones."""
    dead = []
    for entry in files:
        for url in entry["downloads"]:
            request = urllib.request.Request(url, method="HEAD")
            # The CDN now and then drops a connection, so give it a second try.
            for attempt in range(2):
                try:
                    with urllib.request.urlopen(request, timeout=30) as response:
                        if response.status != 200:
                            dead.append((entry["path"], url, f"HTTP {response.status}"))
                    break
                except HTTPError as error:
                    dead.append((entry["path"], url, f"HTTP {error.code}"))
                    break  # the server answered, so retrying would change nothing
                except OSError as error:
                    reason = str(error)
                    if attempt == 1:
                        dead.append((entry["path"], url, reason))
                    else:
                        time.sleep(2)
    return dead


def build(index_bytes):
    """Zip the index. Fixed timestamp and permissions keep the output identical."""
    entry = zipfile.ZipInfo("modrinth.index.json", date_time=(1980, 1, 1, 0, 0, 0))
    entry.compress_type = zipfile.ZIP_DEFLATED
    entry.external_attr = 0o644 << 16
    with zipfile.ZipFile(PACK, "w") as pack:
        pack.writestr(entry, index_bytes)


def main(argv):
    index_bytes = INDEX.read_bytes()
    index = json.loads(index_bytes)
    problems = validate(index)
    if "--check" in argv:
        for path, url, reason in check_downloads(index["files"]):
            problems.append(f"files[{path}]: download not reachable ({reason}): {url}")
    for problem in problems:
        print("ERROR:", problem)
    if problems:
        return 1

    build(index_bytes)
    print(f"{PACK.name}  version {index['versionId']}")
    for entry in index["files"]:
        print("  ", entry["path"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
