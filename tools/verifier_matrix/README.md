# Verifier Matrices

Mutation matrices for the three public verifiers. Each candidate submission is derived
from the task's Oracle output with one deliberate error, then graded by the task's real
`tests/test.sh` in the task image (for `cad-model`, in the image built from its
`tests/Dockerfile`). The expected reward of every declared case is fixed in the tool,
independently of the verifier under test.

## Run

```bash
python3 tools/verifier_matrix/run_matrix.py            # all tasks
python3 tools/verifier_matrix/run_matrix.py --task cad-model
```

Requires Docker. Candidate media and logs are written to `runs/verifier_matrix/`
(git-ignored); results are written to `docs/validation/verifier_matrix/<task_id>.json`,
which `INDEX.jsonl` and `bundle.json` are generated from. The exit status is 0 only when
every declared case matches its expectation, so a documented false pass makes the tool exit
non-zero until the verifier changes.

## Files

| File | Role |
|---|---|
| `run_matrix.py` | Orchestrator: builds images, generates candidates, grades each one, writes evidence. Contains the `618-beauty` candidate scenes and the `phone-ad-screen-replacement` case list. |
| `cad_mutants.py` | Runs inside the `cad-model` verifier image: derives 15 mutated solve scripts from the Oracle solution and grades each. |
| `phone_candidates.sh` | Runs inside the `phone-ad-screen-replacement` image: derives 13 candidate videos from the Oracle output with FFmpeg, two of them re-rendered with a modified Oracle script. |

## Results for v1.0.0

| Task | Declared cases | Matched | Findings |
|---|---:|---:|---|
| `cad-model` | 16 | 16 | none |
| `618-beauty` | 12 | 12 | The automated verifier does not judge design quality: a bare three-column layout near minimum sizes receives 1.0. Two probes (designer reference, bare layout) both received 1.0. |
| `phone-ad-screen-replacement` | 14 | 13 | False pass: an audio track that starts 0.5 s late in the container receives 1.0. |

See [`../../docs/VERIFIER_SPEC.md`](../../docs/VERIFIER_SPEC.md) and
[`../../docs/KNOWN_LIMITATIONS.md`](../../docs/KNOWN_LIMITATIONS.md).
