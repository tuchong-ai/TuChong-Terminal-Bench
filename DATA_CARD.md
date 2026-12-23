# Data Card

## Dataset Overview

- **Name:** TuChong-Terminal-Bench v1.0.0 — Public Release (`tuchong-ai/tuchong-terminal-bench`)
- **Scale:** 3 tasks in 3 categories, 46 verifier checks in total (7 / 28 / 11). No agent trajectories.
- **Formats:** Harbor-native task packages under `harbor/tasks/` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`), plus a dataset manifest, indexes, digests and validation evidence.
- **Categories:** `cad-modeling` (1), `graphic-design` (1), `video-editing` (1).
- **Task types:** CAD reconstruction of a part from an engineering drawing; layout composition of a promotional long image under visibility and pairing constraints; green-screen video compositing with perspective tracking and synchronized audio.
- **Environments:** three Docker images built from digest-pinned `python:3.12` bases (Debian 12 or 13) with version-pinned Python packages. Verified architecture: `linux/arm64`.
- **Verifiers:** deterministic Python verifiers run in a separate container against collected artifacts; reward 1.0 iff every check passes.
- **Source:** task packages delivered by their authors at Tuchong AI Lab in Harbor task format (third delivery). The delivered package did not document the origin of the task input media; Tuchong AI Lab confirmed on 2026-12-23 that they are lab-produced or licensed for redistribution (see [Licensing and Third-Party Content](#licensing-and-third-party-content)).
- **License:** TuChong-Terminal-Bench 1.0 Public Dataset License — free for non-commercial academic research and evaluation, no redistribution, citation required; commercial use requires a written license.
- **Release:** tag `v1.0.0`, 2026-12-23; task package versions `1.0.0` (`cad-model`, `618-beauty`) and `0.1.0` (`phone-ad-screen-replacement`).

## Dataset Description

TuChong-Terminal-Bench evaluates terminal agents — models that complete tasks by working
in a shell — on executable professional tasks with objectively checkable deliverables: a
STEP CAD model, a rendered layout description, and a composited video. Each task is a
self-contained Harbor package. The agent receives `instruction.md`, works in the task
container with the supplied inputs and tools, and must leave a deliverable at a declared
path. The verifier reads only that deliverable (and the task's frozen inputs) and decides
pass or fail.

The three tasks differ in what the agent must produce and how the result is checked, which
is why the verifier sizes differ (7, 28 and 11 checks). Check counts describe verifier
structure, not task difficulty.

## Intended Use

- **In scope:** non-commercial academic research and evaluation of terminal agents and
  models; studying task, environment and verifier design; reproducing the reference runs.
- **Out of scope:** commercial use, commercial model training or evaluation, internal
  business evaluation, redistribution, and use as a leaderboard without a difficulty
  calibration (none exists).
- **Not intended as training data in this release:** no agent trajectories are included.
  Oracle solutions are programmatic reference solutions, not model rollouts.

## Task Composition

| Task ID | Task | Category | Instruction language | Verifier checks | Agent timeout | Oracle / NOP |
|---|---|---|---|---:|---:|---|
| `cad-model` | Angled Pull Handle Reconstruction | `cad-modeling` | English | 7 | 7200 s | 1.0 / 0.0 |
| `618-beauty` | 618 Beauty Promo Long-Image Layout | `graphic-design` | Chinese | 28 | 600 s | 1.0 / 0.0 |
| `phone-ad-screen-replacement` | Phone Ad Screen Replacement | `video-editing` | Chinese | 11 | 7200 s | 1.0 / 0.0 |

- **`cad-model`** — inputs: one reference drawing (`preview.svg`, a vector drawing with orthographic views, a section detail and two 3D renders). Deliverable: `/app/out.step`.
  Tools: Python 3.12 with OpenCASCADE bindings (`cadquery-ocp` 7.9.3.1.1). The verifier
  compares the submitted solid with a reference solid on mass properties and probe points.
- **`618-beauty`** — inputs: a task definition, an asset manifest and 22 PNG assets (19
  required elements, 3 optional), and a scene renderer. Deliverable:
  `/app/output/scene.json` for an 800 × 1600 px canvas. Tools: Python 3.12 with Pillow and
  NumPy. The verifier checks 19 visibility/size/uniqueness constraints and 9 pairing
  distances.
- **`phone-ad-screen-replacement`** — inputs: an office plate (4096 × 2160, 9.14 s) and a
  phone ad with audio (1280 × 548, 15.47 s). Deliverable: `/workspace/output/output.mp4`.
  Tools: Python 3.12 with FFmpeg 7.1.6, OpenCV 4.12 and NumPy. The verifier checks the
  delivery specification, the composited picture and the audio.

Per-task digests, timeouts, artifacts and reference results are in `INDEX.jsonl`; task
details are in each `harbor/tasks/<task_id>/task_spec.md`.

## Data Collection

The dataset was assembled from task packages authored in Harbor task format; the
repository adds packaging, documentation, indexes and validation evidence. What is known
about the task input media, from the files themselves:

| Media | Observed facts | Not documented in the delivered package |
|---|---|---|
| `cad-model/environment/preview.svg` | Vector drawing titled "STEP engineering drawing" (1050 × 525) with front, mounting-face and right views, an enlarged section of a mounting foot, Chinese labels and two embedded 3D renders. No third-party watermark. It replaced a watermarked supplier drawing that an earlier delivery shipped as `preview.png`. | Origin of the drawing and of the model the renders were made from. |
| `cad-model/tests/reference.step` | STEP file; header records generation by "TianGong" software on 2026-05-03. Verifier comments call it the supplier model. | Whether it was modelled in-house or obtained from the supplier. |
| `cad-model` task package as a whole | An earlier hand-off of the package named the task `cad-bench/p1ca-10-48` (task schema 1.1); the released package names it `terminal-bench/p1ca-10-48` (schema 1.4) and its verifier report still names the tool `cad-bench`. | Whether the task was authored by Tuchong AI Lab or derives from an existing benchmark. |
| `phone-ad-screen-replacement/…/input1.mp4` | Office shot with an actor and a green-screen monitor; container tag `vid:v036dag10064cvknnr2ljhtfp3617peg`. | Origin and license; consent of the person shown. |
| `phone-ad-screen-replacement/…/input2.mp4` | Phone advertisement with a stereo audio track; container creation time 2026-01-06. | Origin and license of the footage and of the audio. |
| `618-beauty/environment/input/assets/*.png` | 22 PNG assets without embedded metadata: 1 hero image, 3 product images, 2 decoration shapes, 1 call-to-action banner and 15 rendered text images. | Origin of the images; typefaces used for the rendered text. |

Tuchong AI Lab confirmed on 2026-12-23 that all task media in this table are lab-produced or
licensed for redistribution with this release, and that `cad-model` is an in-house task.

The asset manifest `assets.json` lists each asset's kind, description and text. 19 assets
are required by the verifier; 3 are optional (two decoration shapes and a subtitle).

No task contains personal data about individuals other than the person visible in the
office plate. No credentials, private addresses or internal URLs are part of the dataset
(checked by `tools/verify_dataset.py`).

## Task Construction

- Each task is authored as instruction, environment, Oracle solution and verifier, with
  the success condition defined by the verifier: reward 1.0 if and only if all checks
  pass.
- Instructions state the deliverable, the constraints, and how the result is measured.
  Two instructions are written in Chinese and one in English.
- The process by which tasks were selected, authored and reviewed before delivery is not
  documented in the delivered package and is not described here.

## Environment Design

- Each task defines its environment as a Dockerfile with a digest-pinned base image and
  version-pinned Python packages. apt packages and the transitive dependencies of
  `harbor-rewardkit` are not pinned.
- Environments are stateless: all inputs are baked into the image at build time.
  `phone-ad-screen-replacement` verifies its media against `inputs.sha256` during the
  build. There is no setup step after container start and no randomness.
- The verifier runs in a separate container: a dedicated image for `cad-model`, a fresh
  copy of the task image for the other two.
- No task restricts network access; agent containers use Harbor's default public network.
- Details and observed package versions: [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md).

## Verification Method

- Every verifier has a fixed list of checks and a binary reward. Missing artifacts fail
  closed. There is no partial credit.
- `cad-model`: mass properties within 0.5 % and pose-independent probe matching against a
  reference solid (0.20 mm surface offset; fixed bore points).
- `618-beauty`: per-element visible ratio, visible pixel area and minimum height, exactly
  one occurrence per required element, and nearest-anchor pairing distances.
- `phone-ad-screen-replacement`: container, video, audio and duration specification;
  decodability and frame continuity; green removal, scene preservation, ad presence in
  order, and audio matched to the ad at the corresponding time.
- Specification and per-task check lists: [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md).

## Data Quality

**Verified for this release** (evidence in `docs/validation/`, all on `linux/arm64` with
Harbor 0.31.0; lint and Oracle / NOP runs were repeated with Harbor 0.27.0 from a clean
clone with identical results):

| Check | Result |
|---|---|
| Harbor lint | 3/3 tasks pass |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0 (7/7, 28/28, 11/11); 3/3 NOP = 0.0; 0 errored trials |
| Verifier mutation matrices | 41/42 declared cases match their declared expectation: `cad-model` 16/16, `618-beauty` 12/12, `phone-ad-screen-replacement` 13/14 |
| Matrix findings | 1 false pass (`phone-ad-screen-replacement`: delayed audio track start); 1 scope limit (`618-beauty`: design quality is not judged) |
| Task digests | `harbor/dataset.toml` digests equal Harbor's package content hash for all three tasks |
| Dataset integrity | `tools/verify_dataset.py` ALL PASS: indexes, manifests, digests, evidence and checksums agree |
| Residue scan | no local user paths, private keys or Python caches in text files |
| Repeatability | environments, Oracle solutions and verifiers contain no randomness; Oracle and NOP runs were repeated from scratch copies and from the release repository with identical rewards |

**Experimental, off by default:** the optional LLM visual judge of `618-beauty`
(`L2D_VISUAL_JUDGE=1`). It is not part of the reward and was not run or validated for this
release.

**Not verified for this release:**

- Any model result, pass rate or difficulty measurement. No agent was evaluated.
- Native `x86_64` runtime. Images were built and run on `linux/arm64` only.
- Professional or creative review of task quality. The `phone-ad-screen-replacement`
  verifier report marks `professional_review` as pending; no review result is included.
- Independent legal review. The rights in the task media were confirmed by Tuchong AI Lab,
  and the `LICENSE` text was reviewed for consistency with the owner's stated principles
  and approved for publication by Tuchong AI Lab on 2026-12-23; this is not a legal opinion.
- Container vulnerability scanning of the images.
- The accuracy of what a creative professional would consider a correct result for
  `618-beauty` and `phone-ad-screen-replacement` beyond the automated checks.

## Field and Leakage Boundaries

- The agent-facing prompt is `instruction.md`. Do not feed other task files to an agent
  under evaluation.
- `tests/` and `solution/` are never copied into the agent's container.
- `618-beauty/environment/output/` holds a designer reference composition that is not in
  the image and not used by the verifier.
- Hashes and digests in `INDEX.jsonl` and `bundle.json` are for evaluation tooling and are
  not intended as model input.
- Agents under evaluation should not be given this repository: it contains the Oracle
  solutions and the verifier programs.

## Difficulty Calibration Disclosure

**No difficulty labels. Calibration NOT RUN.** The task packages declare no difficulty and
this release assigns none. No multi-model evaluation campaign was run. See
[`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md).

## Licensing and Third-Party Content

- Task content, verifiers, environment definitions, indexes, evidence and documentation:
  Tuchong AI Lab proprietary; public release licensed for non-commercial academic research
  and evaluation (see `LICENSE`).
- Third-party runtime software in the images (Debian packages, Python, OpenCASCADE
  bindings, Pillow, NumPy, OpenCV, FFmpeg and Reward Kit with its dependencies) remains
  under its own licenses; the FFmpeg binaries are built with GPL-licensed components. See
  `THIRD_PARTY_NOTICES.md`.
- The task input media (reference drawing, reference solid, video clips and audio, image
  assets and typefaces) are lab-produced or licensed for redistribution, and `cad-model`
  is an in-house task, as confirmed by Tuchong AI Lab on 2026-12-23; see
  `THIRD_PARTY_NOTICES.md`.
- The Harbor framework is external Apache-2.0 software and is not vendored.

## Known Limitations

- Verified on `linux/arm64` only; native `x86_64` is NOT VERIFIED.
- No difficulty labels; calibration NOT RUN. No model was evaluated.
- Three tasks only; not a representative distribution of terminal work.
- No agent trajectories.
- Agent containers have network access; `cad-model` names a real supplier part number, so
  an agent could try to obtain a supplier CAD model despite the instruction forbidding it.
- `cad-model`: two owner-approved edits relative to the delivered package (`Dockerfile`
  copies `preview.svg`; an instruction sentence about a `THRU` callout was removed).
- `618-beauty`: the automated verifier does not judge design quality; a bare minimal
  layout passes.
- `phone-ad-screen-replacement`: a delayed audio track start passes the audio check;
  automated review only.
- Rebuilt images can differ from the archived ones (unpinned apt packages and transitive
  dependencies).
- Full list: [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md).

## Version Information

- **v1.0.0** (2026-12-23): first public release. Task package versions: `cad-model` 1.0.0,
  `618-beauty` 1.0.0, `phone-ad-screen-replacement` 0.1.0. Built from the third delivery
  of the task packages. Task files are shipped as delivered except for two owner-approved
  edits in `cad-model` (its `Dockerfile` copies `preview.svg`; a sentence about a `THRU`
  callout was removed from the instruction); `README.md` and `task_spec.md` were added to
  each task directory.
- Schema versions: Harbor task schema `1.4`; `bundle.json` schema 1; `INDEX.jsonl` one
  record per task.
- Release assets: prebuilt `linux/arm64` image archive and a one-shot archive; SHA-256 in
  `CHECKSUMS.sha256`, `bundle.json` and the Release notes. See `CHANGELOG.md`.
