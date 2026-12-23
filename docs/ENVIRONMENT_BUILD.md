# Environment Build and Architecture Status

## Image set

| Image | Base (digest-pinned) | Debian / Python | Added packages | Size |
|---|---|---|---|---:|
| `tuchong-terminal-bench/cad-model:v1.0.0` | `python:3.12-slim@sha256:2f17fc044b579bab302c2e8054d3a686e2cb9a83de48e70534b94cd8ebbe06a9` | 13 (trixie) / 3.12.14 | apt `libexpat1`, `libgl1`, `libx11-6`; pip `cadquery-ocp-novtk==7.9.3.1.1`, `cadquery-ocp-proxy==7.9.3.1.1` | 603,745,308 bytes |
| `tuchong-terminal-bench/618-beauty:v1.0.0` | `python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64` | 12 (bookworm) / 3.12.16 | pip `Pillow==11.3.0`, `numpy==2.0.2`, `harbor-rewardkit[image]==0.2.4` | 584,714,415 bytes |
| `tuchong-terminal-bench/phone-ad-screen-replacement:v1.0.0` | `python:3.12.14-slim-trixie@sha256:2f17fc044b579bab302c2e8054d3a686e2cb9a83de48e70534b94cd8ebbe06a9` | 13 (trixie) / 3.12.14 | apt `ffmpeg`, `libglib2.0-0t64`; pip `numpy==2.2.6`, `opencv-python-headless==4.12.0.88` | 819,268,868 bytes |

`cad-model` and `phone-ad-screen-replacement` resolve to the same base image digest (the
current `python:3.12-slim` is the trixie image). The verifier of `cad-model` is built from
`harbor/tasks/cad-model/tests/Dockerfile` with the same base and the same two pinned
OpenCASCADE wheels.

Package versions observed in the archived images (2026-12-23): `libexpat1 2.9.0-1~deb13u1`,
`libgl1 1.7.0-1+b2`, `libx11-6 2:1.8.12-1`, `ffmpeg 7:7.1.6-0+deb13u1`,
`libglib2.0-0t64 2.84.4-3~deb13u5`. All three images run as `root` with the Dockerfile's
default command.

## Build contract

```bash
cd harbor && bash build.sh
```

`build.sh` takes the image tags from `images/images.jsonl`, so they match the manifest.
The Dockerfiles use:

- a base image pinned by digest;
- local build contexts only (`environment/`); no host-specific paths;
- exact versions for every package installed with `pip`, and an integrity check
  (`sha256sum -c inputs.sha256`) for the media of `phone-ad-screen-replacement`.

Network access is required for a from-scratch build (Docker Hub, `deb.debian.org`,
`pypi.org`). Harbor builds the same Dockerfiles itself for every trial because the tasks do
not set `docker_image`; it relies on Docker's layer cache after the first build.

## Verified architecture: linux/arm64

All runtime validation evidence for this release — Harbor lint, Oracle / NOP reference
runs, the verifier mutation matrices and the archived images — was produced on a native
`linux/arm64` Docker engine (Docker Desktop 29.10.1 on an Apple Silicon Mac) with Harbor
0.31.0 and, with identical results, Harbor 0.27.0; the whole sequence was reproduced from
a clean clone.

**Native x86_64 is NOT VERIFIED.** The images were not built or run on an x86_64 host for
this release. The base images and every pinned wheel are published for x86_64, so a build is
expected to succeed, but that is not verification. Do not claim x86_64 support without a
certification run on real x86_64 hardware.

## Prebuilt image archive

Release asset `TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst` contains the three images
above (`docker save`, zstd-compressed). Load it with:

```bash
zstd -d images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst -o /tmp/tuchong-terminal-bench-images.tar
docker load -i /tmp/tuchong-terminal-bench-images.tar
```

`images/images.jsonl` records each image's ID, platform, size and build time. Rebuild the
archive from locally built images with `python3 tools/build_image_archive.py`.

## Reproducibility caveats

- apt packages (`ffmpeg`, `libexpat1`, `libgl1`, `libx11-6`, `libglib2.0-0t64`) are not
  version-pinned. Their versions follow the Debian repository at build time, so a rebuild
  can differ from the archived images.
- `harbor-rewardkit[image]` pulls about sixty transitive dependencies that are not pinned.
  They are present in the `618-beauty` image because its verifier reuses the task image.
- Python dependencies are version-pinned but not hash-pinned; pip resolves metadata at
  build time.
- The archived images are the reference runtime for this release. Rebuilt images are
  functionally equivalent but not byte-identical.
- See [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md).
