# Verifier Specification

Each task has a self-contained verifier under `harbor/tasks/<task_id>/tests/`, entered
through `tests/test.sh`. In Harbor the verifier runs in a separate container against the
collected artifacts and writes its result to `/logs/verifier/`; `reward.json` takes
precedence over `reward.txt`.

**Reward rule (all tasks):** `reward = 1.0` iff every check passes; otherwise `0.0`. There
is no partial credit. A missing artifact fails closed with `reward = 0`. A verifier that
produces no reward file is a verifier error in Harbor, not a score.

## Summary

| Task | Checks | Where it runs | What it reads |
|---|---:|---|---|
| `cad-model` | 7 | Dedicated image built from `tests/Dockerfile` (Python 3.12 + OpenCASCADE) | `/app/out.step`, `tests/reference.step` |
| `618-beauty` | 28 | Fresh copy of the task image | `/app/output/scene.json`, `/app/input/*`, `tests/requirements.json` |
| `phone-ad-screen-replacement` | 11 | Fresh copy of the task image | `/workspace/output/output.mp4`, `/workspace/Media/*` |

## cad-model — Angled Pull Handle Reconstruction (7 checks)

`tests/checks.py` imports the submitted STEP file and compares it with the reference solid
`tests/reference.step`:

- **valid STEP solid** — ISO-10303-21 header, importable, exactly one solid (a compound
  with several shapes is rejected), valid and closed.
- **volume, surface area, principal moment 1–3** — within a relative tolerance of 0.5 % of
  the reference.
- **geometry and blind bores** — pose-independent probe matching: the submission's inertia
  frame is aligned to the reference frame under each right-handed axis orientation, and
  every probe point sampled on the reference's faces (±0.20 mm) and in the two bores (entry
  chamfer, pilot wall, cone transition, tip) must classify as material or air exactly as in
  the reference.

## 618-beauty — 618 Beauty Promo Long-Image Layout (28 checks)

`tests/test.sh` runs `tests/evaluate_scene.py` with `tests/requirements.json`. The scene is
parsed and rendered by the same runtime the agent uses (`l2d_scene.py`), then:

- **19 `asset_visible` checks** — each required element appears exactly once (a second
  occurrence fails the element) with at least the required visible ratio, visible pixel area
  (alpha × accumulated transmittance of the layers above, inside the canvas) and display
  height (scaled, before rotation).
- **9 `nearest_group_member` checks** — each coupon threshold, product name and price lies
  within its maximum gap of its intended partner and at least 8 px closer to that partner
  than to any other candidate of the same kind. Gaps are measured between the alpha bounding
  boxes after scaling and rotation.

Exit status 0 writes `{"reward": 1.0}`, exit status 3 writes `{"reward": 0.0}` (including a
missing or unreadable `scene.json`, a mismatched `task_id`, more than 128 layers, or a scene
over 2 MB). The verifier does not evaluate reading order, hierarchy, contrast or aesthetics.
An optional LLM visual judge exists (`L2D_VISUAL_JUDGE=1`); it is off by default, needs a
model and API key, and only adds a diagnostic `visual` score.

## phone-ad-screen-replacement — Phone Ad Screen Replacement (11 checks)

`tests/test.sh` runs `tests/verify.py` with FFprobe, FFmpeg and OpenCV:

- **Delivery** — `output_present`; `media_container` (exactly two streams, MP4 family, not
  QuickTime); `video_spec` (one H.264 `yuv420p` stream, 4096 × 2160, square pixels, within
  0.02 fps of 29.97); `audio_spec` (one AAC stream, 48 kHz, 2 channels); `duration`
  (9.05–9.25 s).
- **Content** — `decodable`; `continuous_picture` (sampled frame count matches the plate).
- **Brief** — `green_screen_replaced` (no green pixels left inside the eroded screen quad);
  `original_scene_preserved` (pixels away from the screen, and the ring just outside it,
  match the plate); `advertisement_in_screen_in_order` (per-sample luma correlation of the
  rectified screen with the ad frame at the same time, within a set of allowed framings; at
  most 10 % of the samples may fall below 0.72); `original_ad_audio` (half-second windows of
  the output matched against the ad audio at the corresponding time within ±0.2 s).

The verifier's JSON report also records `"professional_review": "pending"`. No professional
review result is part of the reward or of this release.

## Independent verifier testing

During release validation each verifier was exercised with a mutation matrix:
candidate submissions derived from the Oracle output with one deliberate error each, graded
by the real `tests/test.sh` in the task (or verifier) image. Expected rewards are declared
by the test tool, not derived from the verifier. Results are recorded in
`docs/validation/verifier_matrix/` and summarized in `INDEX.jsonl`.

| Task | Declared cases | Matched expectation | Findings |
|---|---:|---:|---|
| `cad-model` | 16 | 16 | none |
| `618-beauty` | 12 | 12 | 1 (design quality is not judged) |
| `phone-ad-screen-replacement` | 14 | 13 | 1 (false pass: delayed audio track start) |

Two further findings come from probe submissions without a declared expectation:

- `cad-model`: the Oracle solid rigidly rotated and translated receives `reward = 1.0`, as
  the instruction promises; a 1 % uniform scale and a missing entry chamfer (about 1 mm³ per
  bore) are rejected.
- `618-beauty`: both the designer reference composition and a bare three-column layout with
  every element near its minimum size receive `reward = 1.0`.

Reproduce with `python3 tools/verifier_matrix/run_matrix.py` (requires Docker). The
findings and their consequences are listed in [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md).

## Boundaries that are intentionally not auto-adjudicated

- `618-beauty`: design quality beyond the tabulated visibility and pairing constraints.
- `cad-model`: geometry that stays inside the verifier's tolerances (0.5 % on mass
  properties, 0.20 mm on surface probes, and the fixed bore probe points).
- `phone-ad-screen-replacement`: visual quality of the composite (edges, blur, colour),
  and synchronization defects that do not shift audio samples relative to their timestamps
  (see the false pass above).
