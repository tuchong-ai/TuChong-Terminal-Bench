# Changelog

All notable changes to the public TuChong-Terminal-Bench dataset are documented
here. Versions follow the dataset release version.

## v1.0.0 — 2026-12-23

First public release: three Harbor-native terminal-agent tasks from the third
delivery of the task packages (46 fixed verifier checks in total), with public
packaging, validation evidence and tooling.

### Added

- `harbor/tasks/cad-model` — CAD reconstruction of an angled pull handle from an
  engineering drawing (Python + OpenCASCADE, 7 verifier checks, Oracle / NOP
  1.0 / 0.0).
- `harbor/tasks/618-beauty` — layout composition of an 800 × 1600 px promotional
  long image under visibility and pairing constraints (Pillow + NumPy, 28
  verifier checks, Oracle / NOP 1.0 / 0.0).
- `harbor/tasks/phone-ad-screen-replacement` — green-screen video compositing
  with perspective tracking and synchronized original audio (FFmpeg + OpenCV,
  11 verifier checks, Oracle / NOP 1.0 / 0.0).
- `README.md` and `README.zh-CN.md`, `DATA_CARD.md` and `DATA_CARD.zh-CN.md`,
  `LICENSE`, `NOTICE`, `THIRD_PARTY_NOTICES.md`, `CITATION.cff`, and the
  social preview under `assets/`.
- `INDEX.jsonl`, `bundle.json`, `CHECKSUMS.sha256`, `harbor/dataset.toml`,
  `images/images.jsonl`, `harbor/build.sh`.
- `tools/build_release.py` (regenerates the derived files), `tools/verify_dataset.py`
  (independent integrity verification), `tools/reference_runs.py` (Harbor lint /
  Oracle / NOP with evidence collection), `tools/verifier_matrix/` (mutation
  matrices for the three verifiers), `tools/build_image_archive.py` (packs the task
  images into the Release archive) and `tools/build_oneshot.py` (builds the one-shot
  archive).
- `docs/`: task, Harbor, verifier, environment, difficulty and limitations
  documents, the validation evidence under `docs/validation/`, and
  `docs/RELEASE_REPORT.md`.
- GitHub Release `v1.0.0` with the prebuilt `linux/arm64` image archive and a
  one-shot archive of the repository plus the images.

### Packaging relative to the delivered task packages

Task files are shipped as delivered except for two edits in `cad-model`, both
approved by the task owner, and the per-task `README.md` and `task_spec.md`,
which are documentation that Harbor does not read to run a task:

- `cad-model/environment/Dockerfile` now copies `preview.svg`. The delivered
  file still copied `preview.png`, which the delivery had removed, so the task
  image could not be built.
- `cad-model/instruction.md` no longer contains the sentence about an
  automated `THRU` callout; the delivered drawing has no such callout. The hole
  specification that followed the sentence is unchanged.

The following were **not** changed and are disclosed instead (see
`docs/KNOWN_LIMITATIONS.md`):

- No task sets `network_mode`; agent containers have network access.
- `phone-ad-screen-replacement`'s verifier accepts an audio track whose
  container start time is delayed.
- `618-beauty`'s automated verifier does not judge design quality.

### Validation summary

Validated from this repository on a native `linux/arm64` Docker host (Docker
Desktop 29.10.1) with Harbor 0.31.0 and with Harbor 0.27.0 (identical results),
and reproduced from a clean clone:

- **Harbor lint:** 3/3 pass.
- **Harbor Oracle / NOP:** 3/3 Oracle = 1.0 (7/7, 28/28, 11/11); 3/3 NOP = 0.0;
  0 errored trials.
- **Verifier mutation matrices:** 41/42 declared cases match their declared
  expectation (`cad-model` 16/16, `618-beauty` 12/12,
  `phone-ad-screen-replacement` 13/14). The single mismatch is a documented
  false pass (delayed audio track start). Two probe submissions recorded.
- **Dataset integrity:** `tools/verify_dataset.py` ALL PASS.

### Known limitations at release

- Verified on `linux/arm64` only; native x86_64 is **NOT VERIFIED**.
- No difficulty labels; difficulty calibration **NOT RUN**.
- No agent trajectories in this release.
- See `docs/KNOWN_LIMITATIONS.md` for all disclosures.

### Owner confirmations

Confirmed by Tuchong AI Lab on 2026-12-23, before publication:

- All task input media listed in `THIRD_PARTY_NOTICES.md` are lab-produced or
  licensed for redistribution with this release.
- `cad-model` is an in-house task; `cad-bench` is an internal name from an
  earlier hand-off.
- The `LICENSE` text was reviewed for consistency with the owner's stated
  principles (public demo data free for non-commercial academic research;
  larger-scale data only with Tuchong AI Lab's authorization) and approved for
  publication. No independent legal review was obtained.
- The repository name follows the lab's naming convention and is intentional.
