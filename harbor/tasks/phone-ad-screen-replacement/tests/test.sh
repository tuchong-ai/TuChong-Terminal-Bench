#!/usr/bin/env bash
set -euo pipefail
mkdir -p /logs/verifier
python /tests/verify.py \
    --video /workspace/output/output.mp4 --sources /workspace/Media \
    --report /logs/verifier/verification.json --reward /logs/verifier/reward.txt
