#!/usr/bin/env python3
"""
build_oneshot.py — build the one-shot Release archive: the repository at a tag plus the
image archive, so that one download gives a fully verifiable copy.

Usage:
    python3 tools/build_oneshot.py --out-dir DIR [--repo ROOT] [--tag TAG]

Extracts to <project>/… (git archive of the tag) with images/<image archive> added. The
image archive must already be present locally (download it from the Release or build it
with tools/build_image_archive.py). Writes <project>-<tag>.tar.zst and a .sha256 sidecar
into --out-dir. Deterministic: every entry carries the tag's commit time.
Python >= 3.11 (tomllib); needs git and zstd.
"""

from __future__ import annotations

import argparse
import hashlib
import io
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


class ZstdWriter:
    """Write-only file object that compresses into a .tar.zst through a zstd child process."""

    def __init__(self, target: Path):
        self.target = target
        self.position = 0
        self.process = subprocess.Popen(["zstd", "-19", "-T0", "-q", "-o", str(target)], stdin=subprocess.PIPE)

    def write(self, data) -> int:
        self.process.stdin.write(data)
        self.position += len(data)
        return len(data)

    def tell(self) -> int:
        return self.position

    def finish(self) -> None:
        self.process.stdin.close()
        if self.process.wait():
            sys.exit(f"error: zstd failed while writing {self.target}")

    def abort(self) -> None:
        self.process.kill()
        self.process.wait()
        self.target.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--tag", help="defaults to the release_tag recorded in bundle.json")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repo.resolve()
    release = tomllib.loads((repo / "tools" / "release.toml").read_text(encoding="utf-8"))["release"]
    tag = args.tag or json.loads((repo / "bundle.json").read_text(encoding="utf-8"))["release_tag"]
    oneshot_name = release["oneshot_archive"]
    project = oneshot_name[: -len(f"-{tag}.tar.zst")]
    image_path = repo / release["image_archive"]
    if not image_path.is_file():
        sys.exit(f"error: {image_path.relative_to(repo)} is missing — download it or run tools/build_image_archive.py")

    def git(*parts: str) -> bytes:
        return subprocess.run(["git", "-C", str(repo), *parts], capture_output=True, check=True).stdout

    raw = git("archive", "--format=tar", f"--prefix={project}/", tag)
    commit_time = int(git("log", "-1", "--format=%ct", tag).decode().strip())

    args.out_dir.mkdir(parents=True, exist_ok=True)
    target = args.out_dir / oneshot_name
    writer = ZstdWriter(target)
    try:
        with tarfile.open(fileobj=io.BytesIO(raw)) as src, tarfile.open(fileobj=writer, mode="w") as dst:
            entries = 0
            for member in src:
                dst.addfile(member, src.extractfile(member) if member.isfile() else None)
                entries += 1
            info = tarfile.TarInfo(f"{project}/{release['image_archive']}")
            info.size, info.mtime, info.mode = image_path.stat().st_size, commit_time, 0o644
            with image_path.open("rb") as handle:
                dst.addfile(info, handle)
        writer.finish()
    except BaseException:
        writer.abort()
        raise

    (args.out_dir / f"{oneshot_name}.sha256").write_text(f"{sha256_of(target)}  {oneshot_name}\n", encoding="utf-8")
    print(f"wrote {target}: {target.stat().st_size} bytes ({entries} repository entries + {release['image_archive']})")
    print(f"sha256 {sha256_of(target)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
