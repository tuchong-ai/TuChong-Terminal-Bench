#!/usr/bin/env python3
"""
reference_runs.py — Harbor reference runs (lint + Oracle + NOP) for every public task.

Usage:
    python3 tools/reference_runs.py [--repo ROOT] [--jobs-dir DIR] [--task ID ...] [--no-write]

Runs, for each task under harbor/tasks/:
    harbor lint <task_dir>
    harbor run -p <task_dir> -a oracle --yes
    harbor run -p <task_dir> -a nop    --yes
and collects the results into docs/validation/harbor-<version>/reference_runs.json, the
evidence file that INDEX.jsonl and bundle.json are generated from. Requires `harbor` on PATH
and Docker. Job outputs stay in the jobs directory (git-ignored).

Exit status is 0 only when every run completed without a verifier/environment exception,
every Oracle reward is 1.0 and every NOP reward is 0.0.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

TASKS = ("cad-model", "618-beauty", "phone-ad-screen-replacement")


def run(command: list[str], cwd: Path, log: Path) -> subprocess.CompletedProcess:
    with log.open("w", encoding="utf-8") as handle:
        return subprocess.run(command, cwd=cwd, stdout=handle, stderr=subprocess.STDOUT, text=True)


def seconds(block: dict | None) -> float | None:
    if not block or not block.get("started_at") or not block.get("finished_at"):
        return None
    parse = lambda value: datetime.fromisoformat(value.replace("Z", "+00:00"))  # noqa: E731
    return round((parse(block["finished_at"]) - parse(block["started_at"])).total_seconds(), 3)


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def checks_from_verifier(task_id: str, verifier_dir: Path) -> tuple[int | None, int | None, list[str], str | None]:
    """(passed, total, failed check names, note) as reported by the task's own verifier output."""
    if task_id == "cad-model":
        path = verifier_dir / "ctrf.json"
        if not path.is_file():
            return None, None, [], "verifier produced no ctrf.json"
        tests = read_json(path)["results"]["tests"]
        failed = [t["name"] for t in tests if t["status"] != "passed"]
        return len(tests) - len(failed), len(tests), failed, None
    if task_id == "618-beauty":
        path = verifier_dir / "evaluation.json"
        if not path.is_file():
            return None, None, [], "verifier produced no evaluation.json"
        data = read_json(path)
        if "error" in data:
            return 0, None, [], data["error"]
        outcomes = data["requirements"]
        failed = [o["id"] for o in outcomes if not o["passed"]]
        return len(outcomes) - len(failed), len(outcomes), failed, None
    if task_id == "phone-ad-screen-replacement":
        path = verifier_dir / "verification.json"
        if not path.is_file():
            return None, None, [], "verifier produced no verification.json"
        checks = read_json(path)["checks"]
        failed = [c["id"] for c in checks if not c["passed"]]
        return len(checks) - len(failed), len(checks), failed, None
    raise KeyError(task_id)


def collect_trial(task_id: str, trial_dir: Path) -> dict:
    result = read_json(trial_dir / "result.json")
    passed, total, failed, note = checks_from_verifier(task_id, trial_dir / "verifier")
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    entry = {
        "trial_name": result["trial_name"],
        "reward": rewards.get("reward"),
        "checks_passed": passed,
        "checks_total": total,
        "failed_checks": failed,
        "verifier_environment_mode": result.get("verifier_environment_mode"),
        "reward_valid": result.get("reward_valid"),
        "exception_info": result.get("exception_info"),
        "environment_setup_sec": seconds(result.get("environment_setup")),
        "agent_execution_sec": seconds(result.get("agent_execution")),
        "verifier_sec": seconds(result.get("verifier")),
    }
    if note:
        entry["note"] = note
    return entry


def docker_facts() -> dict:
    info = subprocess.run(["docker", "info", "--format", "{{.Architecture}}|{{.OperatingSystem}}|{{.ServerVersion}}"],
                          capture_output=True, text=True, check=True).stdout.strip().split("|")
    arch = {"aarch64": "arm64", "x86_64": "amd64"}.get(info[0], info[0])
    return {"architecture": f"linux/{arch}", "docker_operating_system": info[1], "docker_server_version": info[2]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--jobs-dir", type=Path, help="where Harbor writes jobs (default: <repo>/jobs/reference_runs-<timestamp>)")
    parser.add_argument("--task", action="append", choices=TASKS, help="run only this task (repeatable)")
    parser.add_argument("--no-write", action="store_true", help="print the collected evidence without writing it")
    args = parser.parse_args()
    repo = args.repo.resolve()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    jobs_dir = (args.jobs_dir or repo / "jobs" / f"reference_runs-{stamp}").resolve()
    jobs_dir.mkdir(parents=True, exist_ok=True)
    harbor = shutil.which("harbor")
    if not harbor:
        sys.exit("error: harbor not found on PATH")
    version = subprocess.run([harbor, "--version"], capture_output=True, text=True, check=True).stdout.strip()

    evidence = {
        "schema_version": 1,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "harbor_version": version,
        **docker_facts(),
        "host": {"system": platform.system(), "release": platform.release(), "machine": platform.machine()},
        "tasks": {},
    }
    ok = True
    for task_id in args.task or TASKS:
        task_dir = repo / "harbor" / "tasks" / task_id
        logs = jobs_dir / "logs"
        logs.mkdir(exist_ok=True)
        lint = run([harbor, "lint", str(task_dir)], jobs_dir, logs / f"{task_id}_lint.log")
        lint_ok = lint.returncode == 0 and "[invalid-" not in (logs / f"{task_id}_lint.log").read_text(encoding="utf-8")
        ok &= lint_ok
        task_evidence = {"lint": "pass" if lint_ok else "fail"}
        for agent, expected in (("oracle", 1.0), ("nop", 0.0)):
            job_name = f"ref_{task_id}_{agent}"
            code = run([harbor, "run", "-p", str(task_dir), "-a", agent, "--job-name", job_name, "--yes"],
                       jobs_dir, logs / f"{task_id}_{agent}.log").returncode
            job_dir = jobs_dir / "jobs" / job_name
            job = read_json(job_dir / "result.json") if (job_dir / "result.json").is_file() else {}
            stats = job.get("stats") or {}
            trials = sorted(p for p in job_dir.glob("*__*") if p.is_dir())
            if len(trials) != 1:
                ok = False
                task_evidence[agent] = {"reward": None, "checks_passed": None, "checks_total": None, "failed_checks": [],
                                        "n_trials": len(trials), "n_errors": stats.get("n_errored_trials"),
                                        "note": f"harbor run exit code {code}; see {logs.relative_to(repo) if logs.is_relative_to(repo) else logs}/{task_id}_{agent}.log"}
                continue
            entry = collect_trial(task_id, trials[0])
            entry["n_trials"] = stats.get("n_completed_trials", 0) + stats.get("n_errored_trials", 0)
            entry["n_errors"] = stats.get("n_errored_trials", 0)
            ok &= code == 0 and entry["n_errors"] == 0 and entry["reward"] == expected and entry["exception_info"] is None
            task_evidence[agent] = entry
        evidence["tasks"][task_id] = task_evidence
        line = " | ".join(f"{agent}: reward={task_evidence[agent]['reward']} checks={task_evidence[agent]['checks_passed']}/{task_evidence[agent]['checks_total']}"
                          for agent in ("oracle", "nop"))
        print(f"{task_id:30s} lint={'pass' if lint_ok else 'FAIL'} | {line}")

    text = json.dumps(evidence, indent=2, ensure_ascii=False) + "\n"
    if args.no_write:
        print(text)
    else:
        out = repo / "docs" / "validation" / f"harbor-{version}" / "reference_runs.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out.relative_to(repo)}")
    print("REFERENCE RUNS: ALL PASS" if ok else "REFERENCE RUNS: FAILURES (see above)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
