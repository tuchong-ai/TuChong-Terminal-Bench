# Third-Party Notices and Dependency Licenses

The task packages, validation tooling and documentation in this repository are works of
Tuchong AI Lab released under the repository [`LICENSE`](LICENSE). The Docker images built
from the task `environment/Dockerfile`s install unmodified third-party software from Debian
and PyPI. Those components keep their upstream licenses. This file summarizes them; it does
not replace the license files installed in the images under `/usr/share/doc/<package>/copyright`
and in the Python package metadata.

## Major runtime components

| Component | Version / package source | License | Upstream |
|---|---|---|---|
| Debian base (`cad-model`, `phone-ad-screen-replacement`) | Debian 13 trixie via `python:3.12-slim` digest `2f17fc04…` | DFSG-free mix (GPL / LGPL / BSD / MIT / X11) | https://www.debian.org/ |
| Debian base (`618-beauty`) | Debian 12 bookworm via `python:3.12-slim-bookworm` digest `44cf1793…` | DFSG-free mix | https://www.debian.org/ |
| Python | 3.12.14 (`cad-model`, `phone-ad-screen-replacement`), 3.12.16 (`618-beauty`) | PSF-2.0 and permissive histories | https://www.python.org/ |
| FFmpeg / FFprobe | `7:7.1.6-0+deb13u1` (Debian build with GPL components enabled; links `libx264`, `libx265`) | GPL-2.0-or-later (resulting binaries) | https://ffmpeg.org/ |
| x264 | `2:0.164.3108+git31e19f9-2+b1` | GPL-2.0-or-later | https://www.videolan.org/developers/x264.html |
| GLib (`libglib2.0-0t64`) | `2.84.4-3~deb13u5` | LGPL-2.1-or-later | https://gitlab.gnome.org/GNOME/glib |
| expat (`libexpat1`) | `2.9.0-1~deb13u1` | MIT | https://libexpat.github.io/ |
| libgl1 | `1.7.0-1+b2` | MIT | https://gitlab.freedesktop.org/mesa/glu |
| libX11 (`libx11-6`) | `2:1.8.12-1` | X11 (MIT-style) | https://gitlab.freedesktop.org/xorg/lib/libx11 |
| OpenCASCADE Python bindings (`cadquery-ocp-novtk`, `cadquery-ocp-proxy`) | `7.9.3.1.1` | Apache-2.0 as declared in the wheel metadata; upstream Open CASCADE Technology components are distributed by their authors under LGPL-2.1 with an exception | https://github.com/CadQuery/OCP · https://dev.opencascade.org/ |
| Pillow | `11.3.0` | MIT-CMU (historical permission notice and disclaimer) | https://python-pillow.org/ |
| NumPy | `2.0.2` (`618-beauty`), `2.2.6` (`phone-ad-screen-replacement`) | BSD-3-Clause | https://numpy.org/ |
| OpenCV (`opencv-python-headless`) | `4.12.0.88` | Apache-2.0 (plus bundled third-party notices) | https://opencv.org/ |
| Harbor Reward Kit (`harbor-rewardkit[image]`) | `0.2.4` | Apache-2.0 | https://github.com/harbor-framework/harbor |
| Reward Kit transitive dependencies (for example `litellm`, `openai`, `boto3`, `httpx`, `pydantic`, `jsonschema`, `tiktoken`, `huggingface_hub`) | resolved at build time, not pinned | MIT, Apache-2.0, BSD-3-Clause and other permissive licenses; see each package's metadata in the image | PyPI |
| Harbor framework (external, not vendored) | `0.31.0` (tested), `0.27.0` (verified) | Apache-2.0 | https://github.com/harbor-framework/harbor |

`cadquery-ocp-novtk`, Pillow, NumPy and OpenCV are installed only where a task needs them;
see [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md) for the exact image contents.

## Task code and task media

- Task instructions, Dockerfiles, solution scripts and verifier programs under
  `harbor/tasks/` are released under the repository [`LICENSE`](LICENSE). Some file names,
  module names and environment variable names carry identifiers from the authors' pipeline
  (`l2d_scene.py`, "Layer2Design", `L2D_VISUAL_JUDGE*`, the `cad-bench` tool name in a
  verifier report). They are internal identifiers, not third-party components.
- The task packages include input media that agents work on. The source package delivered
  for this release did not document their origin or license. Tuchong AI Lab, as rights
  holder, confirmed on 2026-12-23 that every item below is lab-produced or licensed for
  redistribution with this release. They are listed here so that their status is explicit:

| Item | Task | Description | Status |
|---|---|---|---|
| Task package provenance | `cad-model` | An earlier hand-off of this package named the task `cad-bench/p1ca-10-48` (task schema 1.1); the package released here names it `terminal-bench/p1ca-10-48` (schema 1.4) and its verifier report still names the tool `cad-bench`. | Confirmed by Tuchong AI Lab on 2026-12-23: an in-house task; `cad-bench` is an internal name from an earlier hand-off. |
| `environment/preview.svg` | `cad-model` | Vector engineering drawing titled "STEP engineering drawing" (1050 × 525): front, mounting-face and right views, an enlarged section of a mounting foot, labels in Chinese, and two embedded 3D renders of the part. It carries no third-party watermark. | Confirmed by Tuchong AI Lab on 2026-12-23 as lab-produced or licensed for redistribution with this release. |
| `tests/reference.step` | `cad-model` | STEP solid the verifier compares against. Its code comments call it the supplier model; its file header records an export by "TianGong" CAD software on 2026-05-03. | Confirmed by Tuchong AI Lab on 2026-12-23 as lab-produced or licensed for redistribution with this release. |
| `environment/Media/input1.mp4` | `phone-ad-screen-replacement` | Office shot with an actor at a desk and a green-screen monitor, 4096 × 2160, 9.14 s, no audio. The file carries a video-on-demand identifier in its container tags (`vid:v036dag…`). | Confirmed by Tuchong AI Lab on 2026-12-23 as lab-produced or licensed for redistribution with this release. |
| `environment/Media/input2.mp4` | `phone-ad-screen-replacement` | Phone advertisement, 1280 × 548, 15.47 s, with a stereo audio track. | Confirmed by Tuchong AI Lab on 2026-12-23 as lab-produced or licensed for redistribution with this release. |
| `environment/input/assets/*.png` | `618-beauty` | 22 PNG assets: one hero image, three product images, two decoration shapes, one call-to-action banner and 15 rendered text images. The PNG files carry no embedded metadata. | Confirmed by Tuchong AI Lab on 2026-12-23 as lab-produced or licensed for redistribution with this release. |

Tuchong AI Lab's confirmation covers the depiction of the person in `input1.mp4` and the
typefaces used to render the text assets of `618-beauty`.

No third-party API credentials or licensed commercial application binaries are included in
this repository.

## Compliance notes

- This repository contains Dockerfiles and package metadata, not Debian binary packages or
  prebuilt image layers. The Release image archive contains built images with
  `/usr/share/doc/<package>/copyright` for every installed Debian package.
- The `phone-ad-screen-replacement` image contains FFmpeg binaries built with GPL-licensed
  components. Redistributing that image, or building and distributing works from it,
  requires preserving notices and meeting the source-availability obligations of
  GPL-2.0-or-later and LGPL-2.1-or-later. Debian source archives are available from
  `http://deb.debian.org/debian` and, for a point-in-time snapshot,
  `http://snapshot.debian.org/`; Python package sources are available from PyPI.
- apt packages are not version-pinned in the Dockerfiles, so a rebuild may install different
  versions than the ones listed above; consult the copyright files inside the rebuilt image.
