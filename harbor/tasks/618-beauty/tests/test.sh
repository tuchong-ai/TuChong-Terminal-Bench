#!/bin/sh
set -eu

mkdir -p /logs/verifier
status=0
PYTHONPATH=/app python /tests/evaluate_scene.py /app /app/output/scene.json \
    --requirements /tests/requirements.json --output /logs/verifier/poster.png \
    > /logs/verifier/evaluation.json || status=$?

case "$status" in
    0) printf '{"reward": 1.0}\n' > /logs/verifier/reward.json ;;
    3) printf '{"reward": 0.0}\n' > /logs/verifier/reward.json ;;
    *) exit "$status" ;;
esac

if [ "${L2D_VISUAL_JUDGE:-0}" = 1 ] && [ "$status" = 0 ]; then
    if python /tests/judge_visual.py /logs/verifier/poster.png /app/input/task.json \
        /tests/visual_rubric.json > /logs/verifier/visual.json; then
        python - <<'PY'
import json
from pathlib import Path
reward_path = Path('/logs/verifier/reward.json')
visual_path = Path('/logs/verifier/visual.json')
reward = json.loads(reward_path.read_text())
visual = json.loads(visual_path.read_text())
if visual.get('status') == 'scored':
    reward['visual'] = round(float(visual['score']) / 100.0, 4)
reward_path.write_text(json.dumps(reward, ensure_ascii=False, indent=2) + '\n')
PY
    else
        printf '%s\n' 'Visual judge failed. See visual.json and verifier logs.' >&2
    fi
fi
