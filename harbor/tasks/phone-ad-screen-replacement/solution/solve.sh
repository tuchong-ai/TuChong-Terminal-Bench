#!/usr/bin/env bash
set -euo pipefail
python "$(dirname "$0")/render.py" "${1:-/workspace/Media}" "${2:-/workspace/output/output.mp4}"
