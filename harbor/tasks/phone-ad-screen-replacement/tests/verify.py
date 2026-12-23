import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np


PLATE_SIZE = (1024, 540)
AD_SIZE = (320, 138)
SCREEN_SIZE = (256, 160)
SAMPLE_FPS = 4
AUDIO_RATE = 8000
SCREEN_CORNERS = np.float32([[0, 0], [255, 0], [255, 159], [0, 159]])
EDGE_KERNEL = np.ones((9, 9), dtype=np.uint8)


def run_media(*args):
    return subprocess.run(args, capture_output=True, check=True).stdout


def probe(video):
    return json.loads(run_media(
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video),
    ))


def frames(video, size):
    width, height = size
    raw = run_media(
        "ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", str(video),
        "-t", "9.25", "-an", "-filter_threads", "2",
        "-vf", f"fps={SAMPLE_FPS}:start_time=0,scale={width}:{height}:flags=area",
        "-threads", "1", "-pix_fmt", "bgr24", "-f", "rawvideo", "-",
    )
    return np.frombuffer(raw, np.uint8).reshape(-1, height, width, 3)


def audio(video):
    raw = run_media(
        "ffmpeg", "-v", "error", "-xerror", "-i", str(video), "-map", "0:a:0",
        "-t", "9.5", "-ac", "2", "-ar", str(AUDIO_RATE), "-f", "f32le", "-",
    )
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def delivery(video):
    info = probe(video)
    tracks = info["streams"]
    picture = [stream for stream in tracks if stream["codec_type"] == "video"]
    sound = [stream for stream in tracks if stream["codec_type"] == "audio"]
    v = picture[0] if picture else {}
    a = sound[0] if sound else {}
    frame_rate = float(Fraction(v.get("avg_frame_rate", "0/1").replace("0/0", "0/1")))
    duration = float(info["format"].get("duration") or 0)
    container = info["format"]
    major_brand = container.get("tags", {}).get("major_brand", "").strip()
    return [
        check("delivery", "media_container", len(tracks) == 2 and major_brand != "qt"
              and "mp4" in container["format_name"].split(","), tracks=len(tracks), major_brand=major_brand),
        check("delivery", "video_spec", len(picture) == 1 and v.get("codec_name") == "h264"
              and v.get("pix_fmt") == "yuv420p" and (v.get("width"), v.get("height")) == (4096, 2160)
              and v.get("sample_aspect_ratio") == "1:1" and abs(frame_rate - 30000 / 1001) <= 0.02,
              width=v.get("width"), height=v.get("height"), fps=round(frame_rate, 4),
              codec=v.get("codec_name"), pix_fmt=v.get("pix_fmt"), sar=v.get("sample_aspect_ratio")),
        check("delivery", "audio_spec", len(sound) == 1 and a.get("codec_name") == "aac"
              and a.get("sample_rate") == "48000" and a.get("channels") == 2,
              codec=a.get("codec_name"), sample_rate=a.get("sample_rate"), channels=a.get("channels")),
        check("delivery", "duration", 9.05 <= duration <= 9.25, seconds=round(duration, 4)),
    ]


def check(layer, name, passed, **evidence):
    return {"layer": layer, "id": name, "passed": bool(passed), "evidence": evidence}


def screen_quad(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    green = cv2.inRange(hsv, (32, 32, 80), (95, 255, 255))
    contours = cv2.findContours(green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    if not contours:
        raise RuntimeError("The green screen could not be found in the frozen plate.")
    hull = cv2.convexHull(max(contours, key=cv2.contourArea))
    quad = cv2.approxPolyDP(hull, 5, True).reshape(-1, 2)
    if len(quad) != 4:
        raise RuntimeError("The frozen plate did not yield a four-corner screen.")
    left, right = np.split(quad[np.argsort(quad[:, 0])], 2)
    left = left[np.argsort(left[:, 1])]
    right = right[np.argsort(right[:, 1])]
    return np.float32([left[0], right[0], right[1], left[1]])


def features(image):
    luma = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    vector = cv2.resize(luma, (96, 60), interpolation=cv2.INTER_AREA)
    vector = vector[4:-4, 6:-6].astype(np.float32)
    vector -= vector.mean()
    return vector.flatten() / max(float(np.linalg.norm(vector)), 1)


def allowed_framings(frame):
    for x in (0, 16, 32, 48, 64):
        for y in (0, 8, 16):
            yield features(frame[y:frame.shape[0] - y, x:frame.shape[1] - x])


def visual_checks(plate, ad, output):
    expected = len(plate)
    if abs(len(output) - expected) > 1:
        return [check("content", "continuous_picture", False, frames=len(output), expected=expected)]
    samples = []
    for index, (original, edited) in enumerate(zip(plate, output)):
        quad = screen_quad(original)
        mask = np.zeros(original.shape[:2], dtype=np.uint8)
        cv2.fillConvexPoly(mask, quad.astype(np.int32), 255)
        inside = cv2.erode(mask, EDGE_KERNEL) > 0
        expanded = cv2.dilate(mask, EDGE_KERNEL)
        near_screen = (expanded == 0) & (cv2.dilate(mask, np.ones((31, 31), np.uint8)) != 0)
        difference = cv2.absdiff(original, edited)
        green = cv2.inRange(cv2.cvtColor(edited, cv2.COLOR_BGR2HSV), (33, 58, 95), (95, 255, 255))
        rectified = cv2.warpPerspective(
            edited, cv2.getPerspectiveTransform(quad, SCREEN_CORNERS), SCREEN_SIZE,
        )
        screen = features(rectified)
        similarity = max(float(np.sum(screen * source)) for source in allowed_framings(ad[index]))
        samples.append({
            "seconds": index / SAMPLE_FPS,
            "green_share": round(float(np.count_nonzero(green[inside]) / np.count_nonzero(inside)), 4),
            "outside_error": round(float(difference[expanded == 0].mean()), 3),
            "near_edge_error": round(float(difference[near_screen].mean()), 3),
            "ad_similarity": round(similarity, 3),
        })
    green_frames = [s["seconds"] for s in samples if s["green_share"] > 0.02]
    changed_frames = [s["seconds"] for s in samples
                      if s["outside_error"] > 5 or s["near_edge_error"] > 18]
    mismatched_frames = [s["seconds"] for s in samples if s["ad_similarity"] < 0.72]
    return [
        check("content", "continuous_picture", True, frames=len(output), expected=expected),
        check("brief", "green_screen_replaced", not green_frames, failing_seconds=green_frames,
              max_green_share=max(s["green_share"] for s in samples)),
        check("brief", "original_scene_preserved", not changed_frames, failing_seconds=changed_frames,
              max_outside_error=max(s["outside_error"] for s in samples),
              max_near_edge_error=max(s["near_edge_error"] for s in samples)),
        check("brief", "advertisement_in_screen_in_order", len(mismatched_frames) <= len(samples) * 0.10,
              failing_seconds=mismatched_frames, sample_count=len(samples), samples=samples),
    ]


def audio_check(source, output):
    window = AUDIO_RATE // 2
    radius = AUDIO_RATE // 5
    matching = []
    source_mono = source.mean(axis=1)
    output_mono = output.mean(axis=1)
    for start in range(window, min(len(output_mono), len(source_mono) - radius) - window, window):
        excerpt = output_mono[start:start + window]
        search = source_mono[start - radius:start + window + radius]
        # Match against the corresponding source time, allowing encoder delay.
        if float(np.sqrt(np.mean(excerpt ** 2))) < 0.005:
            similarity = 0.0
        else:
            match = cv2.matchTemplate(search[None, :], excerpt[None, :], cv2.TM_CCOEFF_NORMED)
            similarity = float(match.max())
        matching.append({"seconds": start / AUDIO_RATE, "similarity": round(similarity, 3)})
    failures = [s["seconds"] for s in matching if s["similarity"] < 0.72]
    rms = np.sqrt(np.mean(output ** 2, axis=0))
    passed = len(matching) >= 16 and len(failures) <= len(matching) * 0.10 and min(rms) >= 0.015
    return check("brief", "original_ad_audio", passed, failing_seconds=failures, windows=matching,
                 channel_rms=[round(float(v), 4) for v in rms])


def verify(video, sources):
    present = video.is_file() and video.stat().st_size > 0
    checks = [check("delivery", "output_present", present)]
    if not present:
        return checks
    try:
        checks.extend(delivery(video))
        if not all(item["passed"] for item in checks):
            return checks
        output_frames = frames(video, PLATE_SIZE)
        output_audio = audio(video)
    except subprocess.CalledProcessError as error:
        return checks + [check("content", "decodable", False,
                               diagnostic=error.stderr.decode(errors="replace")[-400:])]
    checks.append(check("content", "decodable", len(output_frames) > 0 and len(output_audio) > 0))
    if not checks[-1]["passed"]:
        return checks
    plate = frames(sources / "input1.mp4", PLATE_SIZE)
    ad = frames(sources / "input2.mp4", AD_SIZE)
    if len(plate) < 36 or len(ad) < len(plate):
        raise RuntimeError("Unexpected duration of the frozen source video.")
    checks.extend(visual_checks(plate, ad, output_frames))
    checks.append(audio_check(audio(sources / "input2.mp4"), output_audio))
    return checks


def main():
    parser = argparse.ArgumentParser(description="Check the phone ad screen replacement.")
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--reward", type=Path)
    args = parser.parse_args()
    cv2.setNumThreads(2)
    checks = verify(args.video, args.sources)
    passed = all(item["passed"] for item in checks)
    report = json.dumps({
        "task": "phone-ad-screen-replacement",
        "automated_pass": passed,
        "professional_review": "pending",
        "checks": checks,
    }, indent=2)
    if args.report:
        args.report.write_text(report + "\n")
    else:
        print(report)
    if args.reward:
        args.reward.write_text(f"{int(passed)}\n")


if __name__ == "__main__":
    main()
