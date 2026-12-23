#!/usr/bin/env python3
"""Run the Harbor Reward Kit visual LLM judge and emit the L2D report format."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path
from statistics import mean, pstdev

from PIL import Image


class JudgeError(RuntimeError):
    pass


def _models() -> list[str]:
    listed = os.environ.get("L2D_VISUAL_JUDGE_MODELS", "")
    if listed.strip():
        values = [item.strip() for item in listed.split(",") if item.strip()]
    else:
        value = os.environ.get("L2D_VISUAL_JUDGE_MODEL", "").strip()
        values = [value] if value else []
    normalized = []
    for value in values:
        normalized.append(value if "/" in value else f"openai/{value}")
    return normalized


def _rewardkit_command() -> list[str]:
    executable = shutil.which("rewardkit")
    if executable:
        return [executable]
    uvx = shutil.which("uvx")
    if uvx:
        return [uvx, "--python", ">=3.12,<3.14", "--from", "harbor-rewardkit[image]==0.2.*", "rewardkit"]
    raise JudgeError("rewardkit or uvx is required for the official LLM judge")


def _make_preview(poster: Path, output: Path) -> None:
    with Image.open(poster) as source:
        image = source.convert("RGB")
        image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        for quality in (82, 72, 62, 52):
            image.save(output, format="JPEG", quality=quality, optimize=True, progressive=True)
            if output.stat().st_size <= 900_000:
                return
        raise JudgeError("compressed judge preview exceeds Reward Kit's 1 MiB file limit")


def _copy_config(task_dir: Path, task: Path, rubric: Path, preview: Path, target: Path) -> None:
    source_toml = task_dir / "visual.toml"
    source_prompt = task_dir / "visual_prompt.md"
    if not source_toml.is_file() or not source_prompt.is_file():
        raise JudgeError(f"missing official judge config in {task_dir}")
    text = source_toml.read_text(encoding="utf-8")
    replacements = {
        '"/app/input/task.json"': json.dumps(str(task.resolve())),
        '"/tests/visual_rubric.json"': json.dumps(str(rubric.resolve())),
        '"/logs/verifier/judge_preview.jpg"': json.dumps(str(preview.resolve())),
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    (target / "visual.toml").write_text(text, encoding="utf-8")
    shutil.copy2(source_prompt, target / "visual_prompt.md")


def _run_one(model: str, tests_dir: Path, workspace: Path, output: Path) -> tuple[dict, dict]:
    env = os.environ.copy()
    api_key = env.get("L2D_VISUAL_JUDGE_API_KEY") or env.get("OPENAI_API_KEY")
    if api_key:
        env["OPENAI_API_KEY"] = api_key
    base_url = env.get("L2D_VISUAL_JUDGE_BASE_URL") or env.get("OPENAI_BASE_URL")
    if base_url:
        env["OPENAI_API_BASE"] = base_url.rstrip("/")
        env["OPENAI_BASE_URL"] = base_url.rstrip("/")
    command = _rewardkit_command() + [
        "--workspace", str(workspace),
        "--output", str(output),
        "--judge", model,
        "--max-concurrent-llm", "1",
        str(tests_dir),
    ]
    completed = subprocess.run(command, env=env, text=True, capture_output=True, timeout=240)
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip().replace("\n", " ")
        raise JudgeError(f"Reward Kit exited {completed.returncode}: {detail[-800:]}")
    try:
        scores = json.loads(output.read_text(encoding="utf-8"))
        details = json.loads(output.with_name("reward-details.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise JudgeError("Reward Kit did not produce valid reward output") from exc
    return scores, details


def _result_from_details(model: str, scores: dict, details: dict, rubric: dict) -> dict:
    detail = details.get("visual") or details.get("reward") or details.get("judge") or {}
    criteria = {item.get("name"): item for item in detail.get("criteria", [])}
    dimensions = {}
    for key, config in rubric["dimensions"].items():
        item = criteria.get(key, {})
        raw = item.get("raw")
        if not isinstance(raw, int):
            raise JudgeError(f"Reward Kit returned no integer score for {key}")
        dimensions[key] = {
            "score": raw,
            "reason": item.get("reasoning", ""),
            "weight": config["weight"],
        }
    judge_info = detail.get("judge", {})
    actual_model = judge_info.get("model") or model
    return {
        "requested_model": model.removeprefix("openai/"),
        "status": "scored",
        "model": actual_model,
        "score": round(float(scores.get("visual", scores.get("reward", detail.get("score", 0.0)))) * 100, 3),
        "dimensions": dimensions,
        "rewardkit": {"kind": detail.get("kind"), "score": detail.get("score")},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("poster", type=Path)
    parser.add_argument("task", type=Path)
    parser.add_argument("rubric", type=Path)
    args = parser.parse_args()
    task = json.loads(args.task.read_text(encoding="utf-8"))
    rubric = json.loads(args.rubric.read_text(encoding="utf-8"))
    models = _models()
    report = {
        "task_id": task["task_id"],
        "rubric_version": rubric["version"],
        "requested_models": [model.removeprefix("openai/") for model in models],
        "judge_engine": "harbor-rewardkit-llm",
    }
    if not models:
        print(json.dumps({**report, "status": "error", "error": "visual judge requires L2D_VISUAL_JUDGE_MODEL(S)"}, ensure_ascii=False, indent=2))
        return 1
    results = []
    reward_details = []
    with tempfile.TemporaryDirectory(prefix="l2d-rewardkit-") as temp:
        root = Path(temp)
        preview = root / "judge_preview.jpg"
        try:
            _make_preview(args.poster, preview)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            _copy_config(Path(__file__).resolve().parent, args.task, args.rubric, preview, tests_dir)
            for index, model in enumerate(models):
                output = root / f"reward-{index}.json"
                try:
                    scores, details = _run_one(model, tests_dir, root, output)
                    reward_details.append({"requested_model": model, "details": details})
                    results.append(_result_from_details(model, scores, details, rubric))
                except (JudgeError, OSError, subprocess.TimeoutExpired) as exc:
                    results.append({"requested_model": model.removeprefix("openai/"), "status": "error", "error": str(exc)})
        except (JudgeError, OSError) as exc:
            results = [{"requested_model": model.removeprefix("openai/"), "status": "error", "error": str(exc)} for model in models]
    log_dir = Path("/logs/verifier")
    if reward_details and log_dir.is_dir():
        (log_dir / "reward-details.json").write_text(
            json.dumps({"visual_judges": reward_details}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    successful = [item for item in results if item["status"] == "scored"]
    if not successful:
        print(json.dumps({**report, "status": "error", "judge_results": results, "error": "all visual judges failed"}, ensure_ascii=False, indent=2))
        return 1
    judge_scores = [item["score"] for item in successful]
    report.update(
        status="scored",
        model=successful[0]["model"] if len(successful) == 1 else "ensemble",
        score=round(mean(judge_scores), 3),
        score_stddev=round(pstdev(judge_scores), 3),
        judge_count=len(successful),
        judge_errors=[item for item in results if item["status"] != "scored"],
        judge_results=results,
    )
    for key, config in rubric["dimensions"].items():
        values = [item["dimensions"][key]["score"] for item in successful]
        report.setdefault("dimension_means", {})[key] = {
            "mean_score": round(sum(values) / len(values), 3),
            "scores": values,
            "weight": config["weight"],
        }
    if len(successful) == 1:
        report["dimensions"] = successful[0]["dimensions"]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
