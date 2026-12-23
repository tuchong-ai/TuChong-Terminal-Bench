# phone-ad-screen-replacement — Phone Ad Screen Replacement (task package v0.1.0)

Harbor-native terminal-agent task: green-screen video compositing with FFmpeg, OpenCV and
NumPy in a digest-pinned `python:3.12.14-slim-trixie` image. The instruction is written in
Chinese.

- Image: `tuchong-terminal-bench/phone-ad-screen-replacement:v1.0.0` (built from `environment/Dockerfile`)
- Agent environment: `/workspace` with read-only source media in `/workspace/Media/`, writable `/workspace/output/` and `/workspace/work/`; network public (Harbor default).
- Verifier: 11 checks, `tests/verify.py`, run in a separate fresh copy of the task image against the collected artifact `/workspace/output/output.mp4`.
- Oracle: `harbor run -p harbor/tasks/phone-ad-screen-replacement -a oracle`; NOP: `-a nop`.
- Known limitation: an audio track whose container start time is pushed late passes the audio check. See [`task_spec.md`](task_spec.md).
