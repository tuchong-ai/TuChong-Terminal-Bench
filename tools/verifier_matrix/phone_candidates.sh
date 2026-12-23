#!/bin/sh
# phone-ad-screen-replacement mutation candidates — runs INSIDE the task image.
# Mounts: this script and the matrix work directory at /work, the task's solution/ at
# /solution (read-only) and environment/Media at /media (read-only). /work/oracle_output.mp4
# must already exist (rendered by run_matrix.py from the unmodified Oracle script).
# Every candidate is written to /work/cand/<case>/output.mp4.
set -eu
ORACLE=/work/oracle_output.mp4
C=/work/cand
ENC="-c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p -threads 4 -c:a aac -ar 48000 -ac 2 -movflags +faststart"
mkdir -p "$C/phone-00-oracle" "$C/phone-01-nop"
cp "$ORACLE" "$C/phone-00-oracle/output.mp4"

gen() { d="$C/$1"; shift; mkdir -p "$d"; ffmpeg -v error -y "$@" "$d/output.mp4"; }
# delivery-spec mutations
gen phone-02-no-audio            -i "$ORACLE" -map 0:v:0 -c:v copy -movflags +faststart
gen phone-03-silent-audio        -i "$ORACLE" -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -ac 2 -shortest
gen phone-04-hd-resolution       -i "$ORACLE" -map 0:v:0 -map 0:a:0 -vf scale=1920:1080 $ENC
gen phone-05-short-duration      -i "$ORACLE" -map 0:v:0 -map 0:a:0 -t 6 -c copy
gen phone-06-plate-only          -i /media/input1.mp4 -i /media/input2.mp4 -map 0:v:0 -map 1:a:0 -vf setsar=1 $ENC -shortest
gen phone-08-scene-altered       -i "$ORACLE" -map 0:v:0 -map 0:a:0 -vf drawbox=x=200:y=1800:w=900:h=300:color=black:t=fill $ENC
gen phone-10-30fps               -i "$ORACLE" -map 0:v:0 -map 0:a:0 -r 30 $ENC
gen phone-11-mov-container       -i "$ORACLE" -map 0:v:0 -map 0:a:0 -c copy -f mov
gen phone-12-audio-start-delayed -i "$ORACLE" -itsoffset 0.5 -i /media/input2.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -ac 2 -shortest
gen phone-13-audio-silence-padded -i "$ORACLE" -map 0:v:0 -map 0:a:0 -c:v copy -af 'adelay=500|500' -c:a aac -ar 48000 -ac 2 -shortest

# content mutations re-rendered from a modified Oracle script
mkdir -p "$C/_src_rev" "$C/phone-07-ad-reversed" "$C/phone-09-green-fringe"
cp /media/input1.mp4 "$C/_src_rev/input1.mp4"
ffmpeg -v error -y -i /media/input2.mp4 -vf reverse -af areverse -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p -c:a aac -ar 48000 -ac 2 "$C/_src_rev/input2.mp4"
python - <<'PY'
from pathlib import Path
source = Path("/solution/render.py").read_text()
old = "quad += np.float32([[-5, -5], [5, -5], [5, 5], [-5, 5]])"
new = "quad += np.float32([[32, 32], [-32, 32], [-32, -32], [32, -32]])"
assert source.count(old) == 1, "shrunken-quad patch did not apply"
Path("/work/render_shrunken_quad.py").write_text(source.replace(old, new))
PY
python /solution/render.py "$C/_src_rev" "$C/phone-07-ad-reversed/output.mp4"
python /work/render_shrunken_quad.py /media "$C/phone-09-green-fringe/output.mp4"
echo "candidates written to $C"
