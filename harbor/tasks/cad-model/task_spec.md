# cad-model — Angled Pull Handle Reconstruction

## Goal

Reconstruct the P1CA-10-48 angled pull handle as one closed solid and export it as a STEP
file to `/app/out.step`.

## Required outcomes

- `/app/out.step` is an ISO-10303-21 STEP file containing exactly one valid closed solid,
  in millimetres. Any rigid placement or orientation is accepted.
- The bar has a constant circular section, Ø10 mm. All four bends have a 15 mm centreline
  radius with tangent transitions. Each inclined leg is 60° from its straight mounting axis;
  each bend from an inclined leg into the straight grip turns 90°.
- The two flat mounting faces lie in one plane. Overall size: 58 mm across the feet, 47 mm
  high from the mounting plane, 40 mm deep; 48 mm between the mounting axes.
- One blind hole on the centre axis of each foot: a smooth Ø4.134 mm pilot bore without
  helical threads, 15.6 mm from the mounting face to the start of the 120° drill point
  (13 mm nominal M5 thread engagement), with a 45° entry chamfer to Ø5 mm.
- The instruction forbids searching for or downloading an existing CAD model of the part.
  This rule is stated to the agent but not technically enforced (the environment has
  network access).

## Environment

- `python:3.12-slim` pinned by digest, plus apt `libexpat1`, `libgl1`, `libx11-6`
  (versions follow Debian trixie at build time) and pip
  `cadquery-ocp-novtk==7.9.3.1.1`, `cadquery-ocp-proxy==7.9.3.1.1`.
- `/app/preview.svg`: vector engineering drawing (1050 × 525) with the front view
  (主视图), the mounting-face view (安装面视图), the right view (右视图) and an enlarged
  A–A section of a mounting foot, dimension and note labels in Chinese, and two embedded
  3D renders of the part. It carries no third-party watermark.
- Resources: 2 CPUs, 4096 MB memory; agent timeout 7200 s; network public (Harbor default).

## Verifier

`tests/checks.py` runs in a separate image built from `tests/Dockerfile` (240 s timeout)
against the collected `/app/out.step` and the reference solid `tests/reference.step`.
7 checks: valid single closed solid; volume; surface area; principal moments 1–3
(relative tolerance 0.5 %); pose-independent surface-probe and blind-bore matching
(probe offset 0.20 mm). `reward = 1` iff all 7 checks pass; otherwise `0`.

## Packaging notes

The released task package differs from the delivered one in two places, both approved by
the task owner; every other file is byte-identical to the delivery.

- `environment/Dockerfile` copies `preview.svg`. The delivered Dockerfile still copied
  `preview.png`, which the delivery had removed, so the task image could not be built.
- `instruction.md` no longer contains the sentence "The preview's automated `THRU`
  callout is incorrect." The delivered drawing has no `THRU` callout; the hole
  specification that followed the sentence is unchanged.
