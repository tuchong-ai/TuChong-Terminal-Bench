#!/usr/bin/env python3
"""
build_image_archive.py — pack the prebuilt task images into the Release image archive.

Usage:
    python3 tools/build_image_archive.py [--repo ROOT] [--level 19]

Runs `docker save` for every image tag listed in images/images.jsonl and compresses the
stream with zstd into the path named by tools/release.toml [release].image_archive
(images/<name>.tar.zst, git-ignored). Prints the size and SHA-256 of the result.
tools/build_release.py records both in bundle.json and CHECKSUMS.sha256.

The images must exist locally first (harbor/build.sh, or a previous docker load).
Python >= 3.11 (tomllib); needs Docker and zstd.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tarfile
import tomllib
from pathlib import Path


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 22), b""):
            digest.update(chunk)
    return digest.hexdigest()


def archived_tags(archive: Path) -> list[str]:
    """RepoTags recorded in the archive's manifest, read back through zstd without loading it."""
    zstd = subprocess.Popen(["zstd", "-dc", str(archive)], stdout=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=zstd.stdout, mode="r|") as tar:
            for member in tar:
                if member.name == "manifest.json":
                    return [tag for item in json.load(tar.extractfile(member)) for tag in item.get("RepoTags", [])]
    finally:
        zstd.stdout.close()
        zstd.wait()
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--level", type=int, default=19, help="zstd compression level (default 19)")
    args = parser.parse_args()
    repo = args.repo.resolve()
    release = tomllib.loads((repo / "tools" / "release.toml").read_text(encoding="utf-8"))["release"]
    rows = [json.loads(line) for line in (repo / "images" / "images.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    tags = [row["tag"] for row in rows]
    archive = repo / release["image_archive"]
    archive.parent.mkdir(parents=True, exist_ok=True)

    save = subprocess.Popen(["docker", "save", *tags], stdout=subprocess.PIPE)
    zstd = subprocess.Popen(["zstd", f"-{args.level}", "-T0", "-f", "-q", "-o", str(archive)], stdin=save.stdout)
    save.stdout.close()  # let zstd own the read end, so `docker save` sees a broken pipe on failure
    failed = [name for name, code in (("zstd", zstd.wait()), ("docker save", save.wait())) if code]
    if failed:
        sys.exit(f"error: {' and '.join(failed)} failed while writing {archive}")
    inside = archived_tags(archive)
    if sorted(inside) != sorted(tags):
        sys.exit(f"error: archive holds {inside}, expected {tags}")
    print(f"wrote {archive.relative_to(repo)}: {archive.stat().st_size} bytes from {len(tags)} images")
    print(f"sha256 {sha256_of(archive)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
