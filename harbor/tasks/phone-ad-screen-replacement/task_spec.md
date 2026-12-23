# phone-ad-screen-replacement — Phone Ad Screen Replacement

## Goal

Composite the supplied phone ad into the green-screen monitor of an office shot and deliver
the result as `/workspace/output/output.mp4`.

## Required outcomes

- Use `/workspace/Media/input1.mp4` (office plate) from its start, keeping the composition,
  the actor's motion, the desk and the monitor bezel.
- Play `/workspace/Media/input2.mp4` (phone ad with audio) from its start, in order and at
  original speed, truncated where the office shot ends, and use its synchronized original
  audio.
- Keep the ad inside the monitor's effective screen area, following the screen's perspective
  and position frame by frame; remove the green screen and the tracking markers; moderate
  centred cropping or colour adjustment of the screen content is allowed.
- Delivery: 4096 × 2160, square pixels, about 29.97 fps, H.264 `yuv420p`, 48 kHz stereo
  AAC, duration 9.05–9.25 s, in an MP4 (not QuickTime) container.

## Environment

- `python:3.12.14-slim-trixie` pinned by digest, plus apt `ffmpeg` and `libglib2.0-0t64`
  (versions follow Debian trixie at build time) and pip `numpy==2.2.6`,
  `opencv-python-headless==4.12.0.88`.
- `/workspace/Media/` is read-only and checked against `inputs.sha256` at build time:
  `input1.mp4` (4096 × 2160, 29.97 fps, 9.142 s, no audio) and `input2.mp4`
  (1280 × 548, AAC 48 kHz stereo, 15.47 s).
- `/workspace/output/` and `/workspace/work/` are writable.
- Resources: 4 CPUs, 8192 MB memory; agent timeout 7200 s; network public (Harbor default).

## Verifier

`tests/test.sh` runs `tests/verify.py` in a separate fresh copy of the task image (Harbor
default 600 s timeout) against the collected `/workspace/output/output.mp4` and the frozen
source media. 11 checks in three layers.

- Delivery: output present, media container, video spec, audio spec, duration.
- Content: decodable, continuous picture.
- Brief: green screen replaced, original scene preserved, advertisement in screen in order,
  original ad audio.

It writes `/logs/verifier/reward.txt`; `reward = 1` iff all 11 checks pass, otherwise `0`.
The verifier's JSON report also carries `"professional_review": "pending"`; no professional
review result is part of the reward or of this release.
