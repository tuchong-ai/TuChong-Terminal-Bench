# Harbor-Native Package (Public Release, v1.0.0)

This directory contains the Harbor-native form of the three public tasks.

## Contents

```text
harbor/
├── build.sh                 # Build the three task images from source
├── dataset.toml             # Dataset manifest with task-tree digests
└── tasks/
    ├── cad-model/                    # CAD reconstruction from a drawing, 7 checks
    ├── 618-beauty/                   # Promotional long-image layout, 28 checks
    └── phone-ad-screen-replacement/  # Green-screen video compositing, 11 checks
```

Each task directory contains `task.toml`, `instruction.md`, `task_spec.md`, `README.md`,
`environment/`, `solution/` and `tests/`.

## Quick start

```bash
cd harbor
bash build.sh        # or: docker load the Release arm64 image archive

# From the repository root:
harbor lint harbor/tasks/cad-model
harbor run -p harbor/tasks/cad-model -a oracle --job-name demo_oracle_cad --yes
harbor run -p harbor/tasks/cad-model -a nop    --job-name demo_nop_cad    --yes
```

Expected: Oracle `reward = 1.0` with all checks passed; NOP `reward = 0.0`.

## Images

- `tuchong-terminal-bench/cad-model:v1.0.0`
- `tuchong-terminal-bench/618-beauty:v1.0.0`
- `tuchong-terminal-bench/phone-ad-screen-replacement:v1.0.0`

`cad-model`'s verifier runs in a separate container built from its `tests/Dockerfile`; the
other two verifiers run in a fresh copy of their task image.

Detailed format, artifacts and disclosures:
[`../docs/HARBOR_FORMAT.md`](../docs/HARBOR_FORMAT.md) and
[`../docs/TASK_FORMAT.md`](../docs/TASK_FORMAT.md).
