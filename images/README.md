# Images

`images.jsonl` lists the Docker images of the three public tasks:

- `tuchong-terminal-bench/cad-model:v1.0.0`
- `tuchong-terminal-bench/618-beauty:v1.0.0`
- `tuchong-terminal-bench/phone-ad-screen-replacement:v1.0.0`

All images are `linux/arm64` (the only architecture verified for this release). The
Dockerfiles are in `harbor/tasks/<task_id>/environment/`; `harbor/build.sh` builds and tags
them.

The prebuilt image archive is distributed as a GitHub Release asset rather than committed to
Git:

```
images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst
```

Download it from the `v1.0.0` Release, verify its SHA-256 (recorded in `CHECKSUMS.sha256`,
`bundle.json` and the Release notes), then load:

```bash
zstd -d images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst -o /tmp/tuchong-terminal-bench-images.tar
docker load -i /tmp/tuchong-terminal-bench-images.tar
```

Alternatively build everything from source with `cd harbor && bash build.sh` (requires
network access to Docker Hub, `deb.debian.org` and `pypi.org`), then rebuild this archive
from the built images with `python3 tools/build_image_archive.py`. The one-shot archive
(`TuChong-Terminal-Bench-v1.0.0.tar.zst`, repository plus image archive) is built from a
tag with `python3 tools/build_oneshot.py --out-dir DIR`.

The task packages do not reference these tags, so Harbor keeps building from the Dockerfiles
when it runs a task; loading the archive makes the validated layers available locally and
lets you inspect or run the exact images that were validated:

```bash
docker run --rm -it tuchong-terminal-bench/cad-model:v1.0.0 bash
```

The `phone-ad-screen-replacement` image contains FFmpeg binaries built with GPL-licensed
components; see `THIRD_PARTY_NOTICES.md` before redistributing it.
