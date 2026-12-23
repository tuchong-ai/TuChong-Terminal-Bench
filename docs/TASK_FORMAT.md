# Task Format

Every public task is a self-contained Harbor task package under
`harbor/tasks/<task_id>/`. The directory name is the task ID.

## Directory layout

```text
harbor/tasks/<task_id>/
├── task.toml                  # Harbor task configuration + metadata
├── instruction.md             # Exact instruction shown to the agent
├── task_spec.md               # Goal, required outcomes, environment, verifier summary
├── README.md                  # Task-level packaging notes
├── environment/
│   ├── Dockerfile             # Task image (digest-pinned base)
│   └── (task inputs: media, assets, runtime scripts)
├── solution/
│   └── solve.sh (+ helpers)   # Oracle reference solution (programmatic, not an agent run)
└── tests/
    ├── test.sh                # Harbor verifier entry point; writes /logs/verifier/reward.*
    ├── (verifier program and its config)
    └── Dockerfile             # Only where the verifier uses a dedicated image (cad-model)
```

Task files other than `README.md` and `task_spec.md` are shipped exactly as delivered,
with two owner-approved exceptions in `cad-model`: its `Dockerfile` copies `preview.svg`
(the delivered file still copied a removed `preview.png`), and an instruction sentence
about a `THRU` callout that the delivered drawing does not contain was removed (see the
task's `task_spec.md`). `README.md` and `task_spec.md` are documentation added for the
public release; Harbor does not read them to run a task.

## `task.toml`

All tasks use Harbor task schema `1.4`.

| Field | Meaning |
|---|---|
| `artifacts` | Absolute in-container paths collected after the agent phase and handed to the verifier. |
| `task.name` | Harbor package name in `org/name` form (`terminal-bench/<id>`); declared by all three tasks in a `[task]` section. |
| `task.version` | Task package version as authored (`1.0.0`, `1.0.0`, `0.1.0`). |
| `metadata.category` | Author-assigned category where present (`cad-model`: `Hardware` / `CAD`; `phone-ad-screen-replacement`: `video-editing`). |
| `metadata.task_type`, `metadata.design_format` | Author-assigned task classification (`618-beauty` only). |
| `[agent]` | Agent timeout. No user is set, so the agent runs as the image default user (`root`). |
| `[environment]` | Resources and build timeout; `workdir` for `phone-ad-screen-replacement`. No `docker_image` and no `network_mode` is set: Harbor builds the image from `environment/Dockerfile` and uses its default public network. |
| `[verifier]` | `environment_mode = "separate"`, timeout. |
| `[verifier.environment]` | Resources of the separate verifier container where the task sets them. |
| `[verifier.env]` | Verifier environment variables (`618-beauty`: pass-through of the optional `L2D_VISUAL_JUDGE*` settings). |

Two metadata points are recorded in `INDEX.jsonl` rather than silently normalized:

- `618-beauty` declares no `category`; its release category `graphic-design` is
  curator-assigned, and `INDEX.jsonl` records this in `category_basis`. The task declares
  `task_type = "grouped_composition"` and `design_format = "poster"` instead. Its name and
  version sit in a `[task]` section since the third delivery, so tools that identify tasks
  by `task.name` (for example `harbor sync`) see all three tasks.
- No task declares `difficulty`. This release ships no difficulty labels.

## Verifier execution

`[verifier] environment_mode = "separate"` runs the verifier in a fresh container after the
agent phase:

- `cad-model` ships `tests/Dockerfile`, so the verifier runs in a dedicated image built from
  it, with `tests/` copied to `/tests/`.
- `618-beauty` and `phone-ad-screen-replacement` have no `tests/Dockerfile`, so Harbor uses
  a fresh copy of the task image and uploads `tests/` to `/tests/` at verify time.

In both cases the collected artifacts are placed at their original absolute paths in the
verifier container, and the verifier reads the task's frozen inputs (assets, source media)
from the fresh image rather than from the agent's container. `tests/test.sh` writes its
result to `/logs/verifier/`; Harbor reads `reward.json` if present, otherwise `reward.txt`,
and treats a missing reward file as a verifier error, not as a score.

## Determinism and artifacts

- Every task is stateless: all inputs are baked into the image or copied at build time.
  `phone-ad-screen-replacement` verifies its two media files against `inputs.sha256` during
  the build.
- There is no randomness in any environment, Oracle solution or verifier. Repeated trials
  differ only in timing.
- Base images are pinned by digest and Python packages by exact version. apt packages
  (`ffmpeg`, `libexpat1`, `libgl1`, `libx11-6`, `libglib2.0-0t64`) and the transitive
  dependencies of `harbor-rewardkit` are not pinned; see
  [`ENVIRONMENT_BUILD.md`](ENVIRONMENT_BUILD.md).
- Oracle solutions (`solution/solve.sh`) are programmatic reference solutions used to prove
  that each task is solvable and that its verifier accepts a correct result. They are not
  agent trajectories.
- Verifiers fail closed on a missing artifact (`reward = 0`).

## Field and leakage boundaries

- The agent-facing prompt is `instruction.md`. Do not feed other task files to an agent
  under evaluation.
- `tests/` and `solution/` are never copied into the agent's container. They are uploaded
  only to the separate verifier container (`tests/`) or run by the Oracle agent
  (`solution/`).
- `618-beauty/environment/output/` holds a designer reference composition (`scene.json`,
  `preview.png`). It is not copied into the image and not used by the verifier; the image
  build copies only `input/` and the three runtime scripts.
- In `INDEX.jsonl` and `bundle.json`, hashes and digests are for evaluation tooling and are
  not intended as model input.
