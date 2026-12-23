# 618-beauty — 618 Beauty Promo Long-Image Layout (task package v1.0.0)

Harbor-native terminal-agent task: constraint-driven poster layout delivered as a scene
JSON, rendered with Pillow and NumPy in a digest-pinned `python:3.12-slim-bookworm` image.
The instruction is written in Chinese.

- Image: `tuchong-terminal-bench/618-beauty:v1.0.0` (built from `environment/Dockerfile`)
- Agent environment: `/app/input/` (task definition, asset manifest, 22 PNG assets) and the scene renderer `/app/render_scene.py`; network public (Harbor default).
- Verifier: 28 checks, `tests/evaluate_scene.py`, run in a separate fresh copy of the task image against the collected artifact `/app/output/scene.json`.
- Oracle: `harbor run -p harbor/tasks/618-beauty -a oracle`; NOP: `-a nop`.
- Known limitation: the automated verifier checks visibility, size, uniqueness and pairing distance; it does not judge design quality. The optional LLM visual judge is off by default. See [`task_spec.md`](task_spec.md).
