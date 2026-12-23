#!/usr/bin/env python3
"""
build_release.py — regenerate the derived release files of TuChong-Terminal-Bench.

Usage:
    python3 tools/build_release.py [--repo ROOT] [--refresh-images] [--check]

Inputs:
    tools/release.toml          hand-maintained release metadata (the only hand-written input)
    harbor/tasks/<id>/          the task packages
    docs/validation/            evidence written by tools/reference_runs.py and
                                tools/verifier_matrix/run_matrix.py (never typed by hand)
    images/<image archive>      optional: when the Release image archive has been
                                downloaded into images/, its SHA-256 and size are recorded

Generates (never hand-edit these):
    INDEX.jsonl                 one record per public task: digests, counts, reference-run evidence
    bundle.json                 machine-readable release manifest
    harbor/dataset.toml         Harbor dataset manifest with per-task content digests
    images/images.jsonl         image manifest — only with --refresh-images (needs Docker and
                                the images built by harbor/build.sh)
    CHECKSUMS.sha256            SHA-256 of every payload file (metadata files excluded by design)

--check recomputes everything in memory and exits 1 if a generated file on disk differs,
so stale numbers and hand edits are caught. Python >= 3.11 (tomllib); no third-party packages.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

# Same convention as the reference TuChong releases: repository/packaging metadata is
# excluded from checksum coverage; every dataset payload, tool, and doc is covered.
# jobs/ and runs/ are local Harbor output directories (git-ignored).
CHECKSUM_EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".git", "node_modules", "jobs", "runs"}
# Matched by name at any depth, except the social-preview directory: only the top-level assets/.
CHECKSUM_EXCLUDE_TOP_DIRS = {"assets"}
CHECKSUM_EXCLUDE_FILES = {"CHECKSUMS.sha256", "README.md", "README.zh-CN.md", "LICENSE",
                          ".gitignore", "CITATION.cff"}
# Harbor's default ignores for task packages (harbor.publisher.packager.DEFAULT_IGNORES).
TASK_IGNORE_DIRS = {"__pycache__"}
TASK_IGNORE_FILES = {".DS_Store"}
TASK_IGNORE_GLOBS = ("*.pyc", "*.swp", "*.swo", "*~")
HARBOR_DEFAULT_VERIFIER_TIMEOUT_SEC = 600.0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_digest(base: Path) -> str:
    """sha256 over sorted `relative_path\\0file_sha256\\n` entries of a directory tree."""
    outer = hashlib.sha256()
    for path in sorted(p for p in base.rglob("*") if p.is_file()):
        outer.update(f"{path.relative_to(base).as_posix()}\0{sha256_file(path)}\n".encode())
    return outer.hexdigest()


def harbor_task_files(task_dir: Path) -> list[Path]:
    """Files Harbor counts toward a task package's content hash (its Packager.collect_files)."""
    files: list[Path] = []
    for name in ("task.toml", "instruction.md", "README.md", "trajectory.json"):
        if (task_dir / name).is_file():
            files.append(task_dir / name)
    for name in ("environment", "tests", "solution", "steps"):
        directory = task_dir / name
        if not directory.is_dir():
            continue
        for path in directory.rglob("*"):
            rel = path.relative_to(task_dir)
            if not path.is_file() or TASK_IGNORE_DIRS & set(rel.parts):
                continue
            if rel.name in TASK_IGNORE_FILES or any(fnmatch.fnmatch(rel.name, g) for g in TASK_IGNORE_GLOBS):
                continue
            files.append(path)
    return sorted(files, key=lambda p: p.relative_to(task_dir).as_posix())


def harbor_content_hash(task_dir: Path) -> str:
    outer = hashlib.sha256()
    for path in harbor_task_files(task_dir):
        outer.update(f"{path.relative_to(task_dir).as_posix()}\0{sha256_file(path)}\n".encode())
    return outer.hexdigest()


def payload_files(repo: Path) -> list[Path]:
    """Every repository file that CHECKSUMS.sha256 must cover."""
    files: list[Path] = []
    for root, dirs, names in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in CHECKSUM_EXCLUDE_DIRS
                         and not (Path(root) == repo and d in CHECKSUM_EXCLUDE_TOP_DIRS))
        for name in names:
            rel = (Path(root) / name).relative_to(repo)
            if rel.as_posix() not in CHECKSUM_EXCLUDE_FILES:
                files.append(rel)
    return sorted(files, key=lambda p: p.as_posix())


def checksums_text(repo: Path, release_assets: dict[str, str] | None = None) -> str:
    entries = {rel.as_posix(): sha256_file(repo / rel) for rel in payload_files(repo)}
    # A Release-hosted asset that has not been downloaded keeps the hash recorded in
    # bundle.json, so the manifest is identical before and after the download.
    for rel, digest in (release_assets or {}).items():
        entries.setdefault(rel, digest)
    return "".join(f"{digest}  {rel}\n" for rel, digest in sorted(entries.items()))


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_evidence(repo: Path, harbor_version: str) -> tuple[dict, dict]:
    validation = repo / "docs" / "validation"
    runs_path = validation / f"harbor-{harbor_version}" / "reference_runs.json"
    if not runs_path.is_file():
        sys.exit(f"error: missing reference-run evidence {runs_path.relative_to(repo)} — run tools/reference_runs.py first")
    runs = read_json(runs_path)
    matrix = {}
    for path in sorted((validation / "verifier_matrix").glob("*.json")):
        data = read_json(path)
        matrix[data["task_id"]] = data
    return runs, matrix


def verifier_mode(task_cfg: dict, task_dir: Path) -> str:
    separate = task_cfg.get("verifier", {}).get("environment_mode") == "separate"
    if separate and (task_dir / "tests" / "Dockerfile").is_file():
        return "separate: dedicated verifier image built from tests/Dockerfile"
    if separate:
        return "separate: fresh copy of the task image (no tests/Dockerfile); tests uploaded at verify time"
    return "shared: verifier runs in the agent's container"


def image_inspect(tag: str) -> dict:
    out = subprocess.run(["docker", "image", "inspect", tag], capture_output=True, text=True, check=True).stdout
    return json.loads(out)[0]


def build_records(repo: Path, release: dict, runs: dict, matrix: dict) -> list[dict]:
    records = []
    for meta in release["tasks"]:
        task_id = meta["id"]
        task_dir = repo / "harbor" / "tasks" / task_id
        cfg = tomllib.loads((task_dir / "task.toml").read_text(encoding="utf-8"))
        task_section = cfg.get("task") or {}
        metadata = cfg.get("metadata") or {}
        oracle, nop = runs["tasks"][task_id]["oracle"], runs["tasks"][task_id]["nop"]
        mx = matrix[task_id]
        if metadata.get("category"):
            basis = f"task.toml [metadata] category={json.dumps(metadata['category'])}"
            if metadata.get("subcategory"):
                basis += f", subcategory={json.dumps(metadata['subcategory'])}"
        else:
            basis = "curator-assigned; task.toml carries no category field"
        records.append({
            "task_id": task_id,
            "release": f"v{release['version']}",
            "task_version": task_section.get("version") or metadata.get("version"),
            "dataset": release["dataset"],
            "harbor_task_name": task_section.get("name") or metadata.get("name"),
            "harbor_task_name_basis": ("task.toml [task].name" if task_section.get("name") else
                                       "task.toml [metadata].name; the task has no [task] section, "
                                       "so Harbor runs it under its directory name"),
            "harbor_task_id": task_id,
            "task_name": meta["name_en"],
            "task_name_zh": meta["name_zh"],
            "summary": meta["summary_en"],
            "summary_zh": meta["summary_zh"],
            "description": task_section.get("description") or meta["summary_en"],
            "keywords": task_section.get("keywords") or [],
            "category": meta["category"],
            "category_basis": basis,
            "task_type": meta["task_type"],
            "instruction_language": meta["instruction_language"],
            "instruction_sha256": sha256_file(task_dir / "instruction.md"),
            "environment_sha256": tree_digest(task_dir / "environment"),
            "tests_sha256": tree_digest(task_dir / "tests"),
            "solution_sha256": tree_digest(task_dir / "solution"),
            "task_tree_sha256": harbor_content_hash(task_dir),
            "harbor_dir": f"harbor/tasks/{task_id}",
            "harbor_task_toml": f"harbor/tasks/{task_id}/task.toml",
            "docker_image": f"{release['image_org']}/{task_id}:v{release['version']}",
            "docker_image_id": None,  # filled from images/images.jsonl below
            "artifacts": [a if isinstance(a, str) else a["source"] for a in cfg.get("artifacts", [])],
            "verifier_entry": f"harbor/tasks/{task_id}/tests/test.sh",
            "verifier_mode": verifier_mode(cfg, task_dir),
            "verifier_timeout_sec": cfg.get("verifier", {}).get("timeout_sec", HARBOR_DEFAULT_VERIFIER_TIMEOUT_SEC),
            "agent_timeout_sec": cfg.get("agent", {}).get("timeout_sec"),
            "verifier_summary": meta["verifier_en"],
            "verifier_summary_zh": meta["verifier_zh"],
            "verifier_checks": oracle["checks_total"],
            "solution": f"harbor/tasks/{task_id}/solution/solve.sh",
            "oracle_reward": oracle["reward"],
            "oracle_checks_passed": oracle["checks_passed"],
            "oracle_checks_total": oracle["checks_total"],
            "nop_reward": nop["reward"],
            "nop_checks_passed": nop["checks_passed"],
            "nop_checks_total": nop["checks_total"],
            "verifier_matrix_cases": mx["declared_cases"],
            "verifier_matrix_passed": mx["declared_passed"],
            "verifier_matrix_probes": len([c for c in mx["cases"] if c.get("kind") == "probe"]),
            "verifier_matrix_findings": mx["findings"],
            "success_condition": "reward == 1.0 iff all verifier checks pass; otherwise 0.0",
            "network_mode": cfg.get("environment", {}).get("network_mode")
                            or "public (Harbor default; not set in task.toml)",
            "architecture": release["architecture"],
            "license": release["license"],
            "source": "Tuchong AI Lab",
        })
    return records


def dataset_toml_text(release: dict, records: list[dict], repo: Path) -> str:
    keywords = ", ".join(json.dumps(k) for k in release["keywords"])
    lines = [
        f"# TuChong-Terminal-Bench v{release['version']} public dataset manifest",
        '# Task digest = sha256 over sorted (relative_path + "\\0" + file_sha256 + "\\n") entries,',
        "# the same file selection as Harbor's package content hash.",
        "[dataset]",
        f"name = {json.dumps(release['dataset'])}",
        f"version = {json.dumps(release['version'])}",
        f"description = {json.dumps(release['description'])}",
        f"keywords = [ {keywords},]",
        "",
        "[[dataset.authors]]",
        'name = "Tuchong AI Lab"',
        "",
    ]
    for record in records:
        lines += ["[[tasks]]",
                  f"name = {json.dumps(record['harbor_task_name'])}",
                  f'digest = "sha256:{harbor_content_hash(repo / record["harbor_dir"])}"', ""]
    return "\n".join(lines)


def verified_harbor_versions(validation: Path, primary: str) -> list[str]:
    """Harbor versions with a reference-run evidence directory, oldest first."""
    def version_key(version: str) -> tuple[int, ...]:
        return tuple(int(part) for part in re.findall(r"\d+", version))

    versions = {primary} | {path.parent.name.removeprefix("harbor-") for path in validation.glob("harbor-*/reference_runs.json")}
    return sorted(versions, key=version_key)


def bundle_dict(repo: Path, release: dict, records: list[dict], previous: dict) -> dict:
    categories: dict[str, int] = {}
    for record in records:
        categories[record["category"]] = categories.get(record["category"], 0) + 1
    archive_rel = release["image_archive"]
    archive_path = repo / archive_rel
    # The image archive is a Release asset, not a tracked file. Its hash is computed when the
    # archive is present locally and otherwise carried over from the previously written bundle.
    if archive_path.is_file():
        archive = {"path": archive_rel, "sha256": sha256_file(archive_path), "size_bytes": archive_path.stat().st_size,
                   "platform": release["architecture"], "format": "zstd-compressed docker save tar"}
    else:
        archive = {k: v for k, v in (previous.get("image_archive") or {}).items() if k not in ("images", "image_count")}
        archive.setdefault("path", archive_rel)
    archive["images"] = [r["docker_image"] for r in records]
    archive["image_count"] = len(records)
    return {
        "schema_version": 1,
        "name": release["title"],
        "dataset": release["dataset"],
        "version": release["version"],
        "task_versions": {r["task_id"]: r["task_version"] for r in records},
        "release_tag": f"v{release['version']}",
        "created_at": None,  # stamp at write time; ignored by --check
        "description": release["description"],
        "task_count": len(records),
        "selected_task_ids": [r["task_id"] for r in records],
        "categories": sorted(categories),
        "category_counts": dict(sorted(categories.items())),
        "total_verifier_checks": sum(r["verifier_checks"] for r in records),
        "formats": {"harbor": {
            "path": "harbor/",
            "description": "Harbor-native task packages (task.toml, instruction.md, environment/, solution/, tests/) "
                           "with dataset manifest and build script"}},
        "architecture": release["architecture"],
        "image_archive": archive,
        "release_assets": ({archive_rel: archive["sha256"]} if archive.get("sha256") else {}),
        "oneshot_archive": {"filename": release["oneshot_archive"],
                            "note": "repository at the release tag plus the image archive; SHA-256 is published in the Release notes"},
        "harbor_version_tested": release["harbor_version_tested"],
        "harbor_versions_verified": verified_harbor_versions(repo / "docs" / "validation", release["harbor_version_tested"]),
        "python_min": release["python_min"],
        "reference_runs": {
            "evidence": f"docs/validation/harbor-{release['harbor_version_tested']}/reference_runs.json",
            "oracle": {r["task_id"]: r["oracle_reward"] for r in records},
            "nop": {r["task_id"]: r["nop_reward"] for r in records},
        },
        "verifier_matrix": {
            "evidence": "docs/validation/verifier_matrix/",
            "declared_cases": sum(r["verifier_matrix_cases"] for r in records),
            "declared_passed": sum(r["verifier_matrix_passed"] for r in records),
            "probes": sum(r["verifier_matrix_probes"] for r in records),
            "findings": {r["task_id"]: r["verifier_matrix_findings"] for r in records if r["verifier_matrix_findings"]},
        },
        "trajectories": {**release["trajectories"], "count": 0},
        "license": release["license"],
        "license_path": release["license_path"],
        "contact": release["contact"],
    }


def images_jsonl(repo: Path, release: dict, records: list[dict], refresh: bool) -> tuple[str, dict]:
    path = repo / "images" / "images.jsonl"
    rows_by_task = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                rows_by_task[row["task_id"]] = row
    rows = []
    for record in records:
        if refresh:
            info = image_inspect(record["docker_image"])
            rows_by_task[record["task_id"]] = {
                "task_id": record["task_id"],
                "tag": record["docker_image"],
                "image_id": info["Id"],
                "platform": f"{info['Os']}/{info['Architecture']}",
                "architecture": info["Architecture"],
                "role": "task",
                "task_dir": record["harbor_dir"],
                "category": record["category"],
                "size_bytes": info["Size"],
                "created_at": info["Created"],
                "source": f"{record['harbor_dir']}/environment/Dockerfile",
                "archive": release["image_archive"],
            }
        if record["task_id"] not in rows_by_task:
            sys.exit(f"error: images/images.jsonl has no entry for {record['task_id']} and --refresh-images was not given")
        rows.append(rows_by_task[record["task_id"]])
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), rows_by_task


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--refresh-images", action="store_true", help="re-read image IDs from local Docker")
    parser.add_argument("--check", action="store_true", help="verify generated files are up to date; write nothing")
    args = parser.parse_args()
    repo = args.repo.resolve()
    config = tomllib.loads((repo / "tools" / "release.toml").read_text(encoding="utf-8"))
    release = {**config["release"], "tasks": config["tasks"], "trajectories": config["trajectories"]}
    runs, matrix = load_evidence(repo, release["harbor_version_tested"])
    records = build_records(repo, release, runs, matrix)

    images_text, image_rows = images_jsonl(repo, release, records, refresh=args.refresh_images)
    for record in records:
        record["docker_image_id"] = image_rows.get(record["task_id"], {}).get("image_id")

    index_text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    dataset_text = dataset_toml_text(release, records, repo)
    previous = read_json(repo / "bundle.json") if (repo / "bundle.json").is_file() else {}
    bundle = bundle_dict(repo, release, records, previous)

    # CHECKSUMS.sha256 covers INDEX.jsonl / bundle.json / dataset.toml themselves, so it is
    # always computed from what is (or will be) on disk, after those files.
    if args.check:
        drift = [rel for rel, text in (("INDEX.jsonl", index_text), ("harbor/dataset.toml", dataset_text))
                 if not (repo / rel).is_file() or (repo / rel).read_text(encoding="utf-8") != text]
        on_disk = read_json(repo / "bundle.json") if (repo / "bundle.json").is_file() else {}
        on_disk.pop("created_at", None)
        bundle.pop("created_at", None)
        if on_disk != bundle:
            drift.append("bundle.json")
        drift += [rel for rel, text in (("CHECKSUMS.sha256", checksums_text(repo, previous.get("release_assets"))),
                                         ("images/images.jsonl", images_text))
                  if not (repo / rel).is_file() or (repo / rel).read_text(encoding="utf-8") != text]
        if drift:
            print("STALE generated files — run tools/build_release.py:", ", ".join(drift))
            return 1
        print(f"OK: INDEX.jsonl, bundle.json, harbor/dataset.toml, images/images.jsonl and CHECKSUMS.sha256 "
              f"match the repository ({len(records)} tasks)")
        return 0

    bundle["created_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (repo / "INDEX.jsonl").write_text(index_text, encoding="utf-8")
    (repo / "harbor" / "dataset.toml").write_text(dataset_text, encoding="utf-8")
    (repo / "images" / "images.jsonl").write_text(images_text, encoding="utf-8")
    (repo / "bundle.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    checksums = checksums_text(repo, bundle["release_assets"])
    (repo / "CHECKSUMS.sha256").write_text(checksums, encoding="utf-8")
    print(f"wrote INDEX.jsonl ({len(records)} tasks), bundle.json, harbor/dataset.toml, images/images.jsonl"
          f"{', refreshed from Docker' if args.refresh_images else ''}, CHECKSUMS.sha256 ({len(checksums.splitlines())} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
