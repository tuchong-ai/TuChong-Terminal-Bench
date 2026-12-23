# 618-beauty — 618 Beauty Promo Long-Image Layout

## Goal

Compose an 800 × 1600 px vertical promotion long image for the 618 mid-year beauty sale
("618 年中美妆大促") as a scene JSON and deliver it to `/app/output/scene.json`.

## Required outcomes

- 19 required elements each appear exactly once: the "618" title; the "年中大促！" subtitle;
  the beauty hero image; the reservation call-to-action; three coupon face values
  (¥30 / ¥50 / ¥80) with their thresholds (满300可用 / 满500可用 / 满800可用); and three
  products (夏季限定腮红 ¥39.8, 柔光眼影盘 ¥59.8, 美妆奢享套装 ¥99.8), each with image,
  name and price.
- Each element meets the minimum visibility tabulated in `instruction.md` (exposure ratio,
  visible pixel area, display height).
- Pairing: coupon face value to threshold at most 90 px apart; product name to price at
  most 90 px; product name to product image at most 140 px; each element at least 8 px
  closer to its intended partner than to any other candidate of the same kind.
- Scene JSON at most 2,000,000 bytes and 128 layers; scale 0.02–8; transformed longest side
  at most 4096 px; combined transformed area at most 32,000,000 px².
- The design intent stated in the instruction (summer atmosphere, reading order, light and
  dark text usage) is not checked by the automated verifier.

## Environment

- `python:3.12-slim-bookworm` pinned by digest, plus pip `Pillow==11.3.0`, `numpy==2.0.2`
  and `harbor-rewardkit[image]==0.2.4` (its transitive dependencies are not pinned).
- `/app/input/`: `task.json`, `assets.json` and 22 PNG assets (19 required; 3 optional:
  two decoration shapes and a subtitle). `/app/render_scene.py` (with `l2d_scene.py`, `scene_operations.py`) renders
  a scene JSON to PNG for previews.
- `environment/output/` holds a designer reference composition (`scene.json`,
  `preview.png`). It is not copied into the image and not used by the verifier.
- Resources: 2 CPUs, 2048 MB memory; agent timeout 600 s; network public (Harbor default).

## Package metadata

`task.toml` declares the package in a `[task]` section (`terminal-bench/618-beauty`,
version 1.0.0) and carries `task_type = "grouped_composition"` and
`design_format = "poster"` under `[metadata]`. It has no category field.

## Verifier

`tests/test.sh` runs `tests/evaluate_scene.py` in a separate fresh copy of the task image
(120 s timeout; verifier environment 1 CPU, 2048 MB, network public) against the collected
`/app/output/scene.json` and `tests/requirements.json`. 28 checks: 19 `asset_visible`
and 9 `nearest_group_member`. Exit status 0 writes `{"reward": 1.0}`, exit status 3
writes `{"reward": 0.0}`; any other exit status is a verifier error.

Optional and off by default: with `L2D_VISUAL_JUDGE=1` and a model plus API key,
`tests/judge_visual.py` runs an LLM visual judge (`tests/visual.toml`,
`tests/visual_rubric.json`) and adds a diagnostic `visual` score to `reward.json`.
It requires network access, is not part of the reward, and was not run for this release.
