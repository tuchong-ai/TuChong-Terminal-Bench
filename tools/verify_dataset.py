#!/usr/bin/env python3
"""
verify_dataset.py — TuChong-Terminal-Bench public release integrity verification.

Usage:
    python3 tools/verify_dataset.py [repo_root]

When repo_root is not specified, defaults to the parent of the tools/ directory.
Python >= 3.11 (tomllib); no third-party packages. Docker is not required.

Checks:
  1. bundle.json is valid JSON and internally consistent
  2. INDEX.jsonl: valid JSON Lines, entry count, required fields, unique task IDs
  3. Every public task directory contains the required task-format files
  4. task.toml metadata matches INDEX.jsonl (name, version, artifacts, verifier mode, timeouts)
  5. Instruction, environment, tests, solution and task-tree hashes match INDEX.jsonl
  6. harbor/dataset.toml task names and content digests match the task trees
  7. images/images.jsonl lists exactly the public task images with the recorded IDs
  8. Validation evidence agrees with INDEX.jsonl and bundle.json (reference runs, matrices)
  9. Generated files are up to date (tools/build_release.py --check)
 10. No local-path, cache or credential residue in dataset files
 11. CHECKSUMS.sha256 covers every payload file and verifies correctly
     (a Release-hosted image archive that has not been downloaded is reported as pending)
  12. Figures quoted in the READMEs, data cards and CHANGELOG equal bundle.json / INDEX.jsonl

Exit status is 0 only when all checks pass.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

try:
    import tomllib  # noqa: F811
except ImportError:  # Python < 3.11
    tomllib = None

REQUIRED_INDEX_FIELDS = [
    "task_id", "release", "task_version", "dataset", "harbor_task_name", "harbor_task_id",
    "task_name", "category", "category_basis", "task_type", "instruction_language",
    "instruction_sha256", "environment_sha256", "tests_sha256", "solution_sha256", "task_tree_sha256",
    "harbor_dir", "harbor_task_toml", "docker_image", "docker_image_id", "artifacts",
    "verifier_entry", "verifier_mode", "verifier_timeout_sec", "agent_timeout_sec",
    "verifier_checks", "solution", "oracle_reward", "oracle_checks_passed", "oracle_checks_total",
    "nop_reward", "nop_checks_passed", "nop_checks_total", "verifier_matrix_cases",
    "verifier_matrix_passed", "verifier_matrix_probes", "verifier_matrix_findings", "success_condition", "network_mode",
    "architecture", "license", "source",
]
REQUIRED_TASK_FILES = ["task.toml", "instruction.md", "README.md", "task_spec.md",
                       "environment/Dockerfile", "solution/solve.sh", "tests/test.sh"]
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".git", "node_modules", "jobs", "runs"}
EXCLUDE_TOP_DIRS = {"assets"}  # the social-preview directory only, not task input assets
EXCLUDE_FILES = {"CHECKSUMS.sha256", "README.md", "README.zh-CN.md", "LICENSE", ".gitignore", "CITATION.cff"}
RELEASE_ASSET_PREFIX = "images/"
FORBIDDEN_PATTERNS = [
    ("local_user_path", re.compile("/" + "Users/[A-Za-z0-9._-]+")),
    ("mac_temp_path", re.compile("/" + "var/folders/")),
    ("private_key", re.compile("BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY")),
]
TEXT_EXTS = {".md", ".txt", ".json", ".jsonl", ".toml", ".py", ".sh", ".svg", ".yaml", ".yml", ".cfg", ".cff"}
TEXT_NAMES = {"Dockerfile", "NOTICE", ".dockerignore", ".gitignore", "build.sh"}
TASK_IGNORE_GLOBS = ("*.pyc", "*.swp", "*.swo", "*~")


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))
    return ok


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_digest(base: Path) -> str:
    outer = hashlib.sha256()
    for path in sorted(p for p in base.rglob("*") if p.is_file()):
        outer.update(f"{path.relative_to(base).as_posix()}\0{sha256_file(path)}\n".encode())
    return outer.hexdigest()


def task_tree_digest(task_dir: Path) -> str:
    """Harbor's package content hash: task.toml, instruction.md, README.md plus environment/, tests/, solution/."""
    files = [task_dir / name for name in ("task.toml", "instruction.md", "README.md", "trajectory.json")
             if (task_dir / name).is_file()]
    for name in ("environment", "tests", "solution", "steps"):
        for path in (task_dir / name).rglob("*") if (task_dir / name).is_dir() else []:
            rel = path.relative_to(task_dir)
            if path.is_file() and "__pycache__" not in rel.parts and rel.name != ".DS_Store" \
                    and not any(fnmatch.fnmatch(rel.name, pattern) for pattern in TASK_IGNORE_GLOBS):
                files.append(path)
    outer = hashlib.sha256()
    for path in sorted(files, key=lambda p: p.relative_to(task_dir).as_posix()):
        outer.update(f"{path.relative_to(task_dir).as_posix()}\0{sha256_file(path)}\n".encode())
    return outer.hexdigest()


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_jsonl(path: Path) -> list[dict] | None:
    try:
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, ValueError):
        return None


def payload_files(repo: Path) -> set[str]:
    files = set()
    for root, dirs, names in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not (Path(root) == repo and d in EXCLUDE_TOP_DIRS)]
        for name in names:
            rel = (Path(root) / name).relative_to(repo).as_posix()
            if rel not in EXCLUDE_FILES:
                files.add(rel)
    return files


def is_text(rel: str) -> bool:
    return Path(rel).suffix in TEXT_EXTS or Path(rel).name in TEXT_NAMES


def documentation_figures(bundle: dict, index: list[dict], images: list[dict] | None) -> dict[str, list[tuple[str, str]]]:
    """Per document, the (label, regex) pair of every figure it quotes from the manifests."""
    per = " / ".join(str(e["verifier_checks"]) for e in index)
    ratio = " · ".join(f"{e['verifier_matrix_passed']}/{e['verifier_matrix_cases']}" for e in index)
    matrix = bundle["verifier_matrix"]
    archive = bundle.get("image_archive") or {}
    layer_bytes = sum(i.get("size_bytes", 0) for i in (images or []))
    tag, arch = bundle["release_tag"], bundle["architecture"]
    tasks, cats = len(index), bundle["categories"]
    total = sum(e["verifier_checks"] for e in index)
    declared, passed, probes = matrix["declared_cases"], matrix["declared_passed"], matrix.get("probes", 0)
    versions = re.escape(" / ".join(f"`{e['task_version']}`" for e in index))
    coverage = [(f"task coverage row `{e['task_id']}`",
                 rf"^\| `{re.escape(e['task_id'])}` \| .* \| {e['verifier_checks']} (?:checks|项检查) \| 1\.0 / 0\.0 \|$")
                for e in index]
    def composition(lang: str) -> list[tuple[str, str]]:
        labels = {"en": {"en": "English", "zh": "Chinese"}, "zh": {"en": "英文", "zh": "中文"}}[lang]
        return [(f"composition row `{e['task_id']}`",
                 rf"^\| `{re.escape(e['task_id'])}` \| .* \| `{re.escape(e['category'])}` \| "
                 rf"{labels[e['instruction_language']]} \| {e['verifier_checks']} \| "
                 rf"{float(e['agent_timeout_sec']):g} s \| 1\.0 / 0\.0 \|$")
                for e in index]

    readme = {
        "en": [
            ("task count row", rf"^\| Tasks · 任务数 \| {tasks} \|$"),
            ("category row", rf"^\| Categories · 类别 \| {len(cats)} \(`{'`, `'.join(cats)}`\) \|$"),
            ("verifier-check row", rf"^\| Fixed verifier checks · 固定验证检查 \| {total} \({per}\) \|$"),
            ("matrix row", rf"^\| Verifier mutation matrix · 验证器变异矩阵 \| {declared} declared cases, "
                           rf"{passed} matched \({ratio}\); {probes} probes \|$"),
            ("trajectories row", r"^\| Agent trajectories · 智能体轨迹 \| 0 \(not included in this release\) \|$"),
            ("architecture row", rf"^\| Verified runtime architecture · 已验证架构 \| `{re.escape(arch)}` \|$"),
            ("image layer size", rf"≈{layer_bytes / 1e9:.1f} GB of image layers"),
        ],
        "zh": [
            ("task count row", rf"^\| 任务数 \| {tasks} \|$"),
            ("category row", rf"^\| 类别 \| {len(cats)}（`{'`、`'.join(cats)}`） \|$"),
            ("verifier-check row", rf"^\| 固定验证检查 \| {total}（{per}） \|$"),
            ("matrix row", rf"^\| 验证器变异矩阵 \| {declared} 个声明用例，{passed} 个符合（{ratio}）；{probes} 个探针 \|$"),
            ("trajectories row", r"^\| 智能体轨迹 \| 0（本版本不含） \|$"),
            ("architecture row", rf"^\| 已验证运行架构 \| `{re.escape(arch)}` \|$"),
            ("image layer size", rf"≈{layer_bytes / 1e9:.1f} GB 镜像层"),
        ],
    }
    card = {
        "en": [("scale line", rf"\*\*Scale:\*\* {tasks} tasks in {len(cats)} categories, "
                              rf"{total} verifier checks in total \({per}\)")],
        "zh": [("scale line", rf"\*\*规模\*\*：{tasks} 个任务，{len(cats)} 个类别，共 {total} 项验证检查（{per}）")],
    }
    documents = {}
    for lang, name, card_name in (("en", "README.md", "DATA_CARD.md"), ("zh", "README.zh-CN.md", "DATA_CARD.zh-CN.md")):
        figures = [("release tag", re.escape(tag)),
                   ("Harbor version", rf"Harbor `{re.escape(bundle['harbor_version_tested'])}`"),
                   ("task package versions row", rf"^\| (?:Task package versions · 任务包版本|任务包版本) \| {versions} \|$"),
                   *coverage, *readme[lang]]
        if archive.get("size_bytes"):
            figures += [("image archive size", rf"{archive['size_bytes']:,} (?:bytes|字节)"),
                        ("image archive size in MiB", rf"≈{archive['size_bytes'] / (1 << 20):.0f} MiB")]
        if archive.get("sha256"):
            figures.append(("image archive SHA-256", archive["sha256"]))
        documents[name] = figures
        documents[card_name] = [("release tag", re.escape(tag)), *composition(lang), *card[lang]]
    documents["CHANGELOG.md"] = [("release tag", re.escape(tag)),
                                 ("verifier matrix total", rf"{passed}/{declared}"),
                                 ("total verifier checks", rf"\b{total}\b")]
    return documents


def verify(repo: Path) -> bool:
    all_ok = True
    print(f"\n=== Verifying: {repo} ===\n")
    if tomllib is None:
        return check("Python >= 3.11 (tomllib)", False)

    # --- 1. bundle.json ---
    bundle = read_json(repo / "bundle.json")
    if bundle is None:
        return check("bundle.json: valid JSON", False)
    all_ok &= check("bundle.json: valid JSON", True)
    selected = bundle.get("selected_task_ids", [])
    all_ok &= check("bundle.json: task_count == len(selected_task_ids)",
                    bundle.get("task_count") == len(selected), f"{bundle.get('task_count')} vs {len(selected)}")
    counts = bundle.get("category_counts", {})
    all_ok &= check("bundle.json: category_counts sum == task_count", sum(counts.values()) == len(selected))
    all_ok &= check("bundle.json: release_tag matches version", bundle.get("release_tag") == f"v{bundle.get('version')}")
    all_ok &= check("bundle.json: trajectories declared absent",
                    bundle.get("trajectories", {}).get("included") is False and bundle.get("trajectories", {}).get("count") == 0)

    # --- 2. INDEX.jsonl ---
    index = read_jsonl(repo / "INDEX.jsonl")
    if index is None:
        return check("INDEX.jsonl: valid JSON Lines", False)
    all_ok &= check("INDEX.jsonl: valid JSON Lines", True)
    all_ok &= check("INDEX.jsonl count == bundle.task_count", len(index) == bundle.get("task_count"),
                    f"{len(index)} vs {bundle.get('task_count')}")
    ids = [entry.get("task_id") for entry in index]
    all_ok &= check("INDEX.jsonl task IDs are unique", len(set(ids)) == len(ids))
    all_ok &= check("INDEX.jsonl task IDs == bundle.selected_task_ids (same order)", ids == selected)
    for entry in index:
        missing = [field for field in REQUIRED_INDEX_FIELDS if field not in entry]
        all_ok &= check(f"{entry.get('task_id', '?')}: INDEX.jsonl has all required fields", not missing,
                        f"missing: {missing}" if missing else "")
    all_ok &= check("bundle.json: total_verifier_checks == sum(INDEX.verifier_checks)",
                    bundle.get("total_verifier_checks") == sum(e.get("verifier_checks", 0) for e in index))
    all_ok &= check("bundle.json: dataset/version/license/harbor fields match INDEX.jsonl",
                    bool(index) and all(e["dataset"] == bundle.get("dataset") and e["release"] == bundle.get("release_tag")
                                        and e["license"] == bundle.get("license") and e["architecture"] == bundle.get("architecture")
                                        for e in index))

    # --- 3./4./5. task directories ---
    for entry in index:
        task_id = entry.get("task_id", "?")
        task_dir = repo / entry.get("harbor_dir", "")
        missing = [name for name in REQUIRED_TASK_FILES if not (task_dir / name).is_file()]
        all_ok &= check(f"{task_id}: all {len(REQUIRED_TASK_FILES)} required task files present", not missing,
                        f"missing: {missing}" if missing else "")
        if missing:
            continue
        cfg = tomllib.loads((task_dir / "task.toml").read_text(encoding="utf-8"))
        task_section, metadata = cfg.get("task") or {}, cfg.get("metadata") or {}
        all_ok &= check(f"{task_id}: harbor_task_name matches task.toml",
                        entry["harbor_task_name"] == (task_section.get("name") or metadata.get("name")))
        all_ok &= check(f"{task_id}: task_version matches task.toml",
                        entry["task_version"] == (task_section.get("version") or metadata.get("version")))
        artifacts = [a if isinstance(a, str) else a["source"] for a in cfg.get("artifacts", [])]
        all_ok &= check(f"{task_id}: artifacts match task.toml", entry["artifacts"] == artifacts)
        separate = cfg.get("verifier", {}).get("environment_mode") == "separate"
        has_tests_dockerfile = (task_dir / "tests" / "Dockerfile").is_file()
        expected_mode = ("separate: dedicated verifier image" if separate and has_tests_dockerfile else
                         "separate: fresh copy of the task image" if separate else "shared:")
        all_ok &= check(f"{task_id}: verifier_mode consistent with tests/Dockerfile", entry["verifier_mode"].startswith(expected_mode))
        all_ok &= check(f"{task_id}: agent/verifier timeouts match task.toml",
                        entry["agent_timeout_sec"] == cfg.get("agent", {}).get("timeout_sec")
                        and entry["verifier_timeout_sec"] == cfg.get("verifier", {}).get("timeout_sec", 600.0))
        for field, target in (("instruction_sha256", sha256_file(task_dir / "instruction.md")),
                              ("environment_sha256", tree_digest(task_dir / "environment")),
                              ("tests_sha256", tree_digest(task_dir / "tests")),
                              ("solution_sha256", tree_digest(task_dir / "solution")),
                              ("task_tree_sha256", task_tree_digest(task_dir))):
            all_ok &= check(f"{task_id}: {field} matches", entry[field] == target)
        all_ok &= check(f"{task_id}: docker_image tag matches release", entry["docker_image"].endswith(f"/{task_id}:v{bundle['version']}"))

    # --- 6. harbor/dataset.toml ---
    try:
        manifest = tomllib.loads((repo / "harbor" / "dataset.toml").read_text(encoding="utf-8"))
        all_ok &= check("harbor/dataset.toml: valid TOML", True)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        manifest = None
        all_ok &= check("harbor/dataset.toml: valid TOML", False, str(exc)[:120])
    if manifest is not None:
        all_ok &= check("harbor/dataset.toml: dataset name/version match bundle.json",
                        manifest["dataset"]["name"] == bundle.get("dataset") and manifest["dataset"]["version"] == bundle.get("version"))
        tasks = manifest.get("tasks", [])
        all_ok &= check("harbor/dataset.toml: task names == INDEX.harbor_task_name (same order)",
                        [t["name"] for t in tasks] == [e["harbor_task_name"] for e in index])
        all_ok &= check("harbor/dataset.toml: task digests == INDEX.task_tree_sha256",
                        [t["digest"] for t in tasks] == [f"sha256:{e['task_tree_sha256']}" for e in index])

    # --- 7. images/images.jsonl ---
    images = read_jsonl(repo / "images" / "images.jsonl")
    if images is None:
        all_ok &= check("images/images.jsonl: valid JSON Lines", False)
    else:
        all_ok &= check("images/images.jsonl: one entry per task (same order)", [i.get("task_id") for i in images] == ids)
        all_ok &= check("images/images.jsonl: tags and image IDs match INDEX.jsonl",
                        all(i.get("tag") == e["docker_image"] and i.get("image_id") == e["docker_image_id"]
                            and i.get("platform") == e["architecture"] for i, e in zip(images, index)))
        all_ok &= check("images/images.jsonl: source Dockerfiles exist",
                        all((repo / i.get("source", "")).is_file() for i in images))
        archive = bundle.get("image_archive", {})
        all_ok &= check("images/images.jsonl: archive path matches bundle.json",
                        bool(images) and all(i.get("archive") == archive.get("path") for i in images))

    # --- 8. validation evidence ---
    version = bundle.get("harbor_version_tested")
    runs = read_json(repo / "docs" / "validation" / f"harbor-{version}" / "reference_runs.json")
    if runs is None:
        all_ok &= check(f"reference-run evidence for Harbor {version}: readable", False)
    else:
        all_ok &= check(f"reference-run evidence: recorded with Harbor {version} on {bundle.get('architecture')}",
                        runs.get("harbor_version") == version and runs.get("architecture") == bundle.get("architecture"))
        for entry in index:
            ev = runs.get("tasks", {}).get(entry["task_id"])
            if ev is None:
                all_ok &= check(f"{entry['task_id']}: reference-run evidence present", False)
                continue
            oracle, nop = ev.get("oracle", {}), ev.get("nop", {})
            all_ok &= check(f"{entry['task_id']}: Oracle/NOP evidence matches INDEX.jsonl",
                            ev.get("lint") == "pass" and oracle.get("reward") == entry["oracle_reward"] == 1.0
                            and nop.get("reward") == entry["nop_reward"] == 0.0
                            and oracle.get("checks_total") == entry["oracle_checks_total"] == entry["verifier_checks"]
                            and oracle.get("checks_passed") == entry["oracle_checks_passed"]
                            and nop.get("checks_passed") == entry["nop_checks_passed"]
                            and nop.get("checks_total") == entry["nop_checks_total"]
                            and oracle.get("n_errors") == 0 and nop.get("n_errors") == 0
                            and oracle.get("exception_info") is None and nop.get("exception_info") is None)
            matrix = read_json(repo / "docs" / "validation" / "verifier_matrix" / f"{entry['task_id']}.json")
            if matrix is None:
                all_ok &= check(f"{entry['task_id']}: verifier-matrix evidence readable", False)
                continue
            cases = matrix.get("cases", [])
            declared = [c for c in cases if c.get("kind") == "declared"]
            recomputed = (len(declared), sum(c.get("result") == "pass" for c in declared))
            all_ok &= check(f"{entry['task_id']}: verifier-matrix evidence matches INDEX.jsonl",
                            matrix.get("task_id") == entry["task_id"]
                            and recomputed == (matrix.get("declared_cases"), matrix.get("declared_passed"))
                            and recomputed == (entry["verifier_matrix_cases"], entry["verifier_matrix_passed"])
                            and all(c.get("result") in ("pass", "fail", "probe") for c in cases)
                            and len(matrix.get("findings", [])) == len(entry["verifier_matrix_findings"])
                            and (recomputed[0] - recomputed[1]) == len([c for c in declared if c.get("result") == "fail"])
                            and entry["verifier_matrix_probes"] == len([c for c in cases if c.get("kind") == "probe"]))
            all_ok &= check(f"{entry['task_id']}: every declared-case mismatch is disclosed as a finding",
                            len([c for c in declared if c.get("result") == "fail"]) <= len(entry["verifier_matrix_findings"]))
    versions_verified = sorted(path.parent.name.removeprefix("harbor-")
                               for path in (repo / "docs" / "validation").glob("harbor-*/reference_runs.json"))
    all_ok &= check("bundle.json: harbor_versions_verified == evidence directories", bundle.get("harbor_versions_verified") == versions_verified,
                    f"{bundle.get('harbor_versions_verified')} vs {versions_verified}")
    for other in versions_verified:
        if other == version:
            continue
        extra = read_json(repo / "docs" / "validation" / f"harbor-{other}" / "reference_runs.json")
        agreed = bool(extra) and extra.get("harbor_version") == other and all(
            (ev := extra["tasks"].get(e["task_id"])) and ev.get("lint") == "pass"
            and ev["oracle"].get("reward") == 1.0 and ev["nop"].get("reward") == 0.0
            and ev["oracle"].get("checks_total") == e["verifier_checks"]
            and ev["oracle"].get("n_errors") == 0 and ev["nop"].get("n_errors") == 0
            for e in index)
        all_ok &= check(f"reference-run evidence for Harbor {other}: Oracle 1.0 / NOP 0.0 on every task", agreed)
    matrix_totals = bundle.get("verifier_matrix", {})
    all_ok &= check("bundle.json: verifier_matrix totals == INDEX.jsonl",
                    matrix_totals.get("declared_cases") == sum(e["verifier_matrix_cases"] for e in index)
                    and matrix_totals.get("declared_passed") == sum(e["verifier_matrix_passed"] for e in index)
                    and matrix_totals.get("probes") == sum(e["verifier_matrix_probes"] for e in index))
    all_ok &= check("bundle.json: reference_runs oracle/nop == INDEX.jsonl",
                    matrix_totals is not None and bundle.get("reference_runs", {}).get("oracle") == {e["task_id"]: e["oracle_reward"] for e in index}
                    and bundle.get("reference_runs", {}).get("nop") == {e["task_id"]: e["nop_reward"] for e in index})

    # --- 9. generated files are what the generator produces ---
    generated = subprocess.run([sys.executable, str(repo / "tools" / "build_release.py"), "--repo", str(repo), "--check"],
                               capture_output=True, text=True)
    all_ok &= check("generated files are up to date (build_release.py --check)", generated.returncode == 0,
                    (generated.stdout + generated.stderr).strip().splitlines()[-1][:160] if (generated.stdout + generated.stderr).strip() else "")

    # --- 10. residue scan ---
    hits = []
    for rel in sorted(payload_files(repo)):
        if not is_text(rel):
            continue
        try:
            text = (repo / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for label, pattern in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                hits.append(f"{rel} ({label})")
    cache_residue = sorted(rel for rel in payload_files(repo) if Path(rel).suffix == ".pyc" or "__pycache__" in Path(rel).parts)
    all_ok &= check("No local-path or credential residue in text files", not hits,
                    f"{len(hits)} hits: {hits[:3]}" if hits else "")
    all_ok &= check("No Python cache residue in the repository tree", not cache_residue,
                    f"{len(cache_residue)} files: {cache_residue[:3]}" if cache_residue else "")

    # --- 11. CHECKSUMS.sha256 ---
    checksums_path = repo / "CHECKSUMS.sha256"
    recorded = {}
    if not checksums_path.is_file():
        all_ok &= check("CHECKSUMS.sha256 exists", False)
    else:
        for line in checksums_path.read_text(encoding="utf-8").splitlines():
            parts = line.split(maxsplit=1)
            if len(parts) == 2 and re.fullmatch(r"[a-f0-9]{64}", parts[0]):
                recorded[parts[1].strip()] = parts[0]
        files = payload_files(repo)
        uncovered = sorted(files - set(recorded))
        all_ok &= check("CHECKSUMS covers all payload files", not uncovered, f"{len(uncovered)} uncovered: {uncovered[:3]}" if uncovered else "")
        stale = sorted(set(recorded) - files)
        pending = [path for path in stale if path.startswith(RELEASE_ASSET_PREFIX)]
        all_ok &= check("CHECKSUMS has no stale entries", len(stale) == len(pending),
                        f"{len(stale) - len(pending)} stale: {[s for s in stale if s not in pending][:3]}" if len(stale) > len(pending) else "")
        if pending:
            expected = bundle.get("image_archive", {}).get("sha256")
            all_ok &= check(f"CHECKSUMS: {len(pending)} Release asset(s) pending download (skipped, not failed)",
                            all(recorded.get(path) == expected for path in pending))
        verified = mismatches = 0
        for rel, expected in sorted(recorded.items()):
            path = repo / rel
            if not path.is_file():
                continue
            verified += 1
            mismatches += sha256_file(path) != expected
        all_ok &= check(f"CHECKSUMS verification ({verified} files verified)", mismatches == 0,
                        f"{mismatches} mismatches" if mismatches else "")

    # --- 12. figures quoted in the documentation equal the manifests ---
    documents = documentation_figures(bundle, index, images if isinstance(images, list) else None)
    documents["docs/RELEASE_REPORT.md"] = [("checksum entry count", rf"CHECKSUMS\.sha256` 共 {len(recorded)} 个条目")]
    for rel, figures in documents.items():
        path = repo / rel
        if not path.is_file():
            all_ok &= check(f"{rel}: present", False)
            continue
        text = path.read_text(encoding="utf-8")
        mismatched = [label for label, pattern in figures if not re.search(pattern, text, re.MULTILINE)]
        all_ok &= check(f"{rel}: {len(figures)} quoted figures match bundle.json / INDEX.jsonl", not mismatched,
                        f"mismatch: {mismatched}" if mismatched else "")

    print("\n" + "=" * 60)
    print(f"Result: {'ALL PASS' if all_ok else 'HAS FAILURES'}")
    print(f"  Tasks:            {len(index)}")
    print(f"  Verifier checks:  {sum(e.get('verifier_checks', 0) for e in index)}")
    print(f"  Harbor tested:    {bundle.get('harbor_version_tested')} on {bundle.get('architecture')}")
    print(f"  Matrix cases:     {sum(e.get('verifier_matrix_passed', 0) for e in index)}/{sum(e.get('verifier_matrix_cases', 0) for e in index)} declared")
    print(f"  Trajectories:     0 (none in this release)")
    print("=" * 60)
    return all_ok


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    sys.exit(0 if verify(root.resolve()) else 1)
