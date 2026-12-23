#!/usr/bin/env python3
"""
run_matrix.py — verifier mutation matrices for the public tasks.

Usage:
    python3 tools/verifier_matrix/run_matrix.py [--repo ROOT] [--task ID ...] [--no-write]

Each candidate submission is graded by the task's real verifier entry point (tests/test.sh)
inside the task image (or, for cad-model, the image built from tests/Dockerfile), exactly as
Harbor runs it. Expected rewards are declared by this tool, independently of the verifier
under test. Results are written to docs/validation/verifier_matrix/<task_id>.json, the
evidence INDEX.jsonl and bundle.json are generated from. Requires Docker and ffmpeg-free
operation: all media processing happens inside the task image.

Exit status is 0 only when every declared case matches its expectation. A mismatch is
reported as a finding, never hidden.
"""

from __future__ import annotations

import argparse
import copy
import json
import shlex
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = ("cad-model", "618-beauty", "phone-ad-screen-replacement")


def docker(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(["docker", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        tail = (result.stderr or result.stdout).strip()[-600:]
        raise RuntimeError(f"docker {' '.join(args[:2])} failed with exit code {result.returncode}:\n{tail}")
    return result


def docker_run(image: str, mounts: list[str], entry: str, command: str, workdir: str | None = None,
               check: bool = True) -> subprocess.CompletedProcess:
    args = ["run", "--rm"]
    for mount in mounts:
        args += ["-v", mount]
    if workdir:
        args += ["-w", workdir]
    return docker(*args, "--entrypoint", entry, image, *shlex.split(command), check=check)


def build(context: Path, dockerfile: Path, tag: str) -> None:
    subprocess.run(["docker", "build", "--progress", "plain", "-f", str(dockerfile), "-t", tag, str(context)],
                   capture_output=True, text=True, check=True)


def record(case, description, kind, expected, reward, passed, total, failed, note=None) -> dict:
    result = "probe" if kind == "probe" else ("pass" if reward == expected else "fail")
    return {"case": case, "description": description, "kind": kind, "expected_reward": expected,
            "actual_reward": reward, "checks_passed": passed, "checks_total": total,
            "failed_checks": failed, "result": result, **({"note": note} if note else {})}


def summarize(task_id: str, image: str, results: list[dict], findings_by_case: dict[str, str]) -> dict:
    """Collect a task's matrix into evidence.

    A finding text is kept only when its case actually demonstrates it: a declared case that
    mismatched its expectation, or a probe that received reward 1.
    """
    declared = [r for r in results if r["kind"] == "declared"]
    findings = [text for case, text in findings_by_case.items()
                if next(r for r in results if r["case"] == case)["result"] == "fail"
                or (next(r for r in results if r["case"] == case)["kind"] == "probe"
                    and next(r for r in results if r["case"] == case)["actual_reward"] == 1)]
    return {
        "task_id": task_id,
        "verifier_entry": f"harbor/tasks/{task_id}/tests/test.sh",
        "verifier_image": image,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cases": results,
        "declared_cases": len(declared),
        "declared_passed": sum(r["result"] == "pass" for r in declared),
        "probe_cases": sum(r["kind"] == "probe" for r in results),
        "findings": findings,
    }


# ----------------------------------------------------------------------------------------------
# cad-model
# ----------------------------------------------------------------------------------------------

def run_cad(repo: Path, release: dict, work: Path) -> dict:
    task = repo / "harbor" / "tasks" / "cad-model"
    verifier = f"{release['image_org']}/cad-model-verifier:v{release['version']}"
    build(task / "tests", task / "tests" / "Dockerfile", verifier)
    out = work / "cad"
    out.mkdir(parents=True, exist_ok=True)
    docker_run(verifier, [f"{HERE / 'cad_mutants.py'}:/work/matrix.py:ro",
                          f"{task / 'solution' / 'solve.py'}:/work/solve.py:ro", f"{out}:/work/out"],
               "python", "/work/matrix.py /work/solve.py /work/out")
    results = json.loads((out / "cad_matrix.json").read_text())
    return summarize("cad-model", verifier, results, {})


# ----------------------------------------------------------------------------------------------
# 618-beauty
# ----------------------------------------------------------------------------------------------

def scene_cases(task: Path) -> list[tuple]:
    oracle = json.loads((task / "solution" / "scene.json").read_text())
    designer = json.loads((task / "environment" / "output" / "scene.json").read_text())

    def layer(scene, asset):
        hits = [l for l in scene["layers"] if l["asset_id"] == asset]
        assert len(hits) == 1, (asset, len(hits))
        return hits[0]

    cases = [("618-00-oracle", "unmodified Oracle solution", "declared", 1, oracle),
             ("618-01-nop", "no scene.json submitted", "declared", 0, None)]

    m = copy.deepcopy(oracle); m["layers"] = [l for l in m["layers"] if l["asset_id"] != "a_50"]
    cases.append(("618-02-missing-asset", "one required element missing (set price ¥99.8 removed)", "declared", 0, m))

    m = copy.deepcopy(oracle); m["layers"].append(dict(layer(m, "a_47"), x=236, y=300))
    cases.append(("618-03-duplicate-asset", "required element shown twice (a second \"618\" title)", "declared", 0, m))

    m = copy.deepcopy(oracle); layer(m, "a_74")["scale"] = 0.10
    cases.append(("618-04-below-min-size", "coupon face value rendered below its minimum height (27 px)", "declared", 0, m))

    m = copy.deepcopy(oracle)
    pos = {a: (layer(m, a)["x"], layer(m, a)["y"]) for a in ("a_25", "a_56", "a_90")}
    layer(m, "a_25")["x"], layer(m, "a_25")["y"] = pos["a_56"]
    layer(m, "a_56")["x"], layer(m, "a_56")["y"] = pos["a_90"]
    layer(m, "a_90")["x"], layer(m, "a_90")["y"] = pos["a_25"]
    cases.append(("618-05-swapped-pairing", "spend thresholds placed under the wrong coupons (cyclic swap)", "declared", 0, m))

    m = copy.deepcopy(oracle); layer(m, "a_86")["y"] -= 260
    cases.append(("618-06-pairing-too-far", "product name moved 260 px away from its product image and price", "declared", 0, m))

    m = copy.deepcopy(oracle); layer(m, "a_83")["x"] = 1000
    cases.append(("618-07-mostly-off-canvas", "hero image pushed mostly outside the canvas (visible ratio < 85 %)", "declared", 0, m))

    m = copy.deepcopy(oracle); m["layers"].append({"asset_id": "a_06", "x": 400, "y": 800, "scale": 3})
    cases.append(("618-08-occluded", "opaque optional layer placed on top of everything (required elements hidden)", "declared", 0, m))

    m = copy.deepcopy(oracle); m["task_id"] = "618-beauty-typo"
    cases.append(("618-09-wrong-task-id", "scene task_id does not match the task", "declared", 0, m))

    m = copy.deepcopy(oracle)
    while len(m["layers"]) <= 128:
        m["layers"].append({"asset_id": "a_06", "x": 400, "y": 800, "scale": 0.05})
    cases.append(("618-10-too-many-layers", "more than 128 layers", "declared", 0, m))

    m = copy.deepcopy(oracle)
    for item in m["layers"]:
        item["x"] = 800 - item["x"]
    cases.append(("618-11-mirrored-layout", "Oracle layout mirrored horizontally (a different valid composition)", "declared", 1, m))

    cases.append(("618-12-designer-reference", "the designer reference composition shipped under environment/output/", "probe", None, designer))

    bare = {"task_id": "618-beauty", "background": "#222451", "layers": []}

    def put(asset, scale, x, y):
        bare["layers"].append({"asset_id": asset, "x": x, "y": y, "scale": scale})

    put("a_47", 0.152, 400, 40)
    put("a_12", 0.156, 400, 118)
    put("a_31", 0.121, 400, 172)
    put("a_83", 0.135, 400, 340)
    for x, value, threshold in ((165, "a_74", "a_25"), (400, "a_19", "a_56"), (635, "a_64", "a_90")):
        put(value, 0.125, x, 520)
        put(threshold, 0.198, x, 566)
    for x, image, name, price in ((165, "a_42", "a_86", "a_37"), (400, "a_68", "a_13", "a_58"), (635, "a_27", "a_79", "a_50")):
        put(image, 0.14, x, 660)
        put(name, 0.21, x, 752)
        put(price, 0.166, x, 797)
    cases.append(("618-13-plain-minimal-layout",
                  "all 19 required elements in three bare columns near minimum size, no decoration, lower half of the canvas empty",
                  "probe", None, bare))
    return cases


def run_618(repo: Path, release: dict, work: Path) -> dict:
    task = repo / "harbor" / "tasks" / "618-beauty"
    image = f"{release['image_org']}/618-beauty:v{release['version']}"
    build(task / "environment", task / "environment" / "Dockerfile", image)
    results = []
    for case, description, kind, expected, scene in scene_cases(task):
        case_dir = work / "618" / case
        (case_dir / "logs").mkdir(parents=True, exist_ok=True)
        mounts = [f"{task / 'tests'}:/tests:ro", f"{case_dir / 'logs'}:/logs/verifier"]
        if scene is not None:
            (case_dir / "scene.json").write_text(json.dumps(scene, ensure_ascii=False, indent=1))
            mounts.append(f"{case_dir / 'scene.json'}:/app/output/scene.json:ro")
        run = docker_run(image, mounts, "sh", "/tests/test.sh", check=False)
        logs = case_dir / "logs"
        reward_file = logs / "reward.json"
        if not reward_file.is_file():
            # test.sh always writes a reward for a readable or missing submission; anything
            # else is a harness failure and must not be recorded as a verifier result.
            raise RuntimeError(f"{case}: verifier produced no reward.json (exit {run.returncode}): {(run.stderr or run.stdout).strip()[-400:]}")
        reward = json.loads(reward_file.read_text())["reward"]
        passed = total = None
        failed: list[str] = []
        note = None
        evaluation = logs / "evaluation.json"
        if evaluation.is_file() and evaluation.stat().st_size:
            data = json.loads(evaluation.read_text())
            if "error" in data:
                passed, note = 0, data["error"]
            else:
                outcomes = data["requirements"]
                failed = [o["id"] for o in outcomes if not o["passed"]]
                passed, total = len(outcomes) - len(failed), len(outcomes)
        results.append(record(case, description, kind, expected, reward, passed, total, failed, note))
    findings = {"618-13-plain-minimal-layout":
                "The automated verifier accepts a bare three-column layout with every required element near its "
                "minimum size and the lower half of the canvas empty (reward 1.0): it checks visibility, size, "
                "uniqueness and pairing distance, not design quality."}
    return summarize("618-beauty", image, results, findings)


# ----------------------------------------------------------------------------------------------
# phone-ad-screen-replacement
# ----------------------------------------------------------------------------------------------

PHONE_CASES = [
    ("phone-00-oracle", "unmodified Oracle output", "declared", 1),
    ("phone-01-nop", "no output.mp4 submitted", "declared", 0),
    ("phone-02-no-audio", "audio track removed", "declared", 0),
    ("phone-03-silent-audio", "audio replaced by silence", "declared", 0),
    ("phone-04-hd-resolution", "1920×1080 instead of 4096×2160", "declared", 0),
    ("phone-05-short-duration", "duration cut to 6 s", "declared", 0),
    ("phone-06-plate-only", "office plate delivered untouched (no screen replacement), ad audio muxed", "declared", 0),
    ("phone-07-ad-reversed", "advertisement played in reverse inside the screen, its audio reversed", "declared", 0),
    ("phone-08-scene-altered", "black box painted over the desk outside the screen area", "declared", 0),
    ("phone-09-green-fringe", "composite quad shrunk, leaving a green fringe around the screen content", "declared", 0),
    ("phone-10-30fps", "30 fps instead of 29.97", "declared", 0),
    ("phone-11-mov-container", "QuickTime container instead of MP4", "declared", 0),
    ("phone-12-audio-start-delayed", "audio track start time pushed 0.5 s late in the container (samples unchanged)", "declared", 0),
    ("phone-13-audio-silence-padded", "500 ms of silence padded before the ad audio (sample-level desync)", "declared", 0),
]
PHONE_FINDINGS = {
    "phone-12-audio-start-delayed":
        "False pass: an output whose audio track starts 0.5 s late (container start_time, samples unchanged) "
        "receives reward 1.0 although players would render the audio late. The verifier decodes audio to raw PCM, "
        "which omits the leading gap, so this form of desynchronization is invisible to the audio check. A "
        "sample-level 500 ms delay is rejected.",
}


def run_phone(repo: Path, release: dict, work: Path) -> dict:
    task = repo / "harbor" / "tasks" / "phone-ad-screen-replacement"
    image = f"{release['image_org']}/phone-ad-screen-replacement:v{release['version']}"
    build(task / "environment", task / "environment" / "Dockerfile", image)
    root = work / "phone"
    root.mkdir(parents=True, exist_ok=True)
    common = [f"{task / 'environment' / 'Media'}:/media:ro", f"{root}:/work", f"{task / 'solution'}:/solution:ro"]
    docker_run(image, common, "python", "/solution/render.py /media /work/oracle_output.mp4")
    docker_run(image, common + [f"{HERE / 'phone_candidates.sh'}:/work/phone_candidates.sh:ro"], "sh", "/work/phone_candidates.sh")
    results = []
    for case, description, kind, expected in PHONE_CASES:
        candidate = root / "cand" / case
        (candidate / "logs").mkdir(parents=True, exist_ok=True)
        mounts = [f"{task / 'tests'}:/tests:ro", f"{task / 'environment' / 'Media'}:/workspace/Media:ro",
                  f"{candidate / 'logs'}:/logs/verifier"]
        if (candidate / "output.mp4").is_file():
            mounts.append(f"{candidate / 'output.mp4'}:/workspace/output/output.mp4:ro")
        run = docker_run(image, mounts, "bash", "/tests/test.sh", check=False)
        logs = candidate / "logs"
        reward_file = logs / "reward.txt"
        if not (reward_file.is_file() and reward_file.read_text().strip()):
            raise RuntimeError(f"{case}: verifier produced no reward.txt (exit {run.returncode}): {(run.stderr or run.stdout).strip()[-400:]}")
        reward = int(reward_file.read_text().strip())
        passed = total = None
        failed: list[str] = []
        report = logs / "verification.json"
        if report.is_file():
            checks = json.loads(report.read_text())["checks"]
            failed = [c["id"] for c in checks if not c["passed"]]
            passed, total = len(checks) - len(failed), len(checks)
        results.append(record(case, description, kind, expected, reward, passed, total, failed))
    return summarize("phone-ad-screen-replacement", image, results, PHONE_FINDINGS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=HERE.parent.parent)
    parser.add_argument("--task", action="append", choices=TASKS)
    parser.add_argument("--work", type=Path, help="scratch directory for candidates and logs (default: <repo>/runs/verifier_matrix, git-ignored)")
    parser.add_argument("--no-write", action="store_true", help="print the evidence JSON without writing it")
    args = parser.parse_args()
    repo = args.repo.resolve()
    release = tomllib.loads((repo / "tools" / "release.toml").read_text(encoding="utf-8"))["release"]
    work = (args.work or repo / "runs" / "verifier_matrix").resolve()
    work.mkdir(parents=True, exist_ok=True)
    runners = {"cad-model": run_cad, "618-beauty": run_618, "phone-ad-screen-replacement": run_phone}
    ok = True
    for task_id in args.task or TASKS:
        evidence = runners[task_id](repo, release, work)
        for item in evidence["cases"]:
            flag = item["result"].upper()
            print(f"[{flag:5s}] {item['case']:30s} expected={item['expected_reward']} actual={item['actual_reward']} "
                  f"checks={item['checks_passed']}/{item['checks_total']} failed={item['failed_checks']}")
        for text in evidence["findings"]:
            print(f"       FINDING: {text}")
        print(f"{task_id}: {evidence['declared_passed']}/{evidence['declared_cases']} declared cases PASS, "
              f"{evidence['probe_cases']} probe(s), {len(evidence['findings'])} finding(s)")
        ok &= evidence["declared_passed"] == evidence["declared_cases"]
        if not args.no_write:
            out = repo / "docs" / "validation" / "verifier_matrix" / f"{task_id}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("VERIFIER MATRICES: ALL DECLARED CASES PASS" if ok else "VERIFIER MATRICES: DECLARED-CASE MISMATCHES (see findings)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
