# cad-model — Angled Pull Handle Reconstruction (task package v1.0.0)

Harbor-native terminal-agent task: parametric CAD authoring with Python and OpenCASCADE
(`cadquery-ocp`) in a digest-pinned `python:3.12-slim` image.

- Image: `tuchong-terminal-bench/cad-model:v1.0.0` (built from `environment/Dockerfile`)
- Agent environment: `/app` containing `preview.svg` (vector engineering drawing with front, mounting-face and right views, an enlarged section of a mounting foot, and two 3D renders; labels in Chinese); OCP 7.9.3.1.1; network public (Harbor default).
- Verifier: 7 checks, `tests/checks.py`, run in a dedicated image built from `tests/Dockerfile` against the collected artifact `/app/out.step`.
- Oracle: `harbor run -p harbor/tasks/cad-model -a oracle`; NOP: `-a nop`.
- Known limitation: the instruction forbids downloading an existing CAD model of the part, but the environment has network access and nothing enforces the rule.
- Packaging notes: two edits relative to the delivered task package, approved by the task owner. `environment/Dockerfile` copies `preview.svg` (the delivered file still copied the removed `preview.png`, so the image did not build), and the instruction sentence about a `THRU` callout was removed (the delivered drawing contains no such callout). See [`task_spec.md`](task_spec.md).
