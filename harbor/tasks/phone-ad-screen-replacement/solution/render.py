import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np


def render(sources, output, crop=False):
    opts = [cv2.CAP_PROP_N_THREADS, 2]
    plate = cv2.VideoCapture(str(sources / "input1.mp4"), cv2.CAP_FFMPEG, opts)
    ad_path = sources / "input2.mp4"
    ad = cv2.VideoCapture(str(ad_path), cv2.CAP_FFMPEG, opts)
    if not plate.isOpened() or not ad.isOpened():
        raise RuntimeError("Could not open the source media.")
    output.parent.mkdir(parents=True, exist_ok=True)
    size = (4096, 2160)
    command = [
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24",
        "-video_size", "4096x2160", "-framerate", "30000/1001", "-i", "-",
        "-i", str(ad_path), "-map", "0:v:0", "-map", "1:a:0", "-vf", "setsar=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast", "-crf", "18",
        "-threads", "4", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-shortest",
        "-movflags", "+faststart", str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        while True:
            have_frame, frame = plate.read()
            if not have_frame:
                break
            have_insert, insert = ad.read()
            if not have_insert:
                raise RuntimeError("The insert ended before the plate.")
            small_plate = cv2.resize(frame, (1024, 540), interpolation=cv2.INTER_AREA)
            green = cv2.inRange(cv2.cvtColor(small_plate, cv2.COLOR_BGR2HSV), (32, 32, 80), (95, 255, 255))
            contours = cv2.findContours(green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
            hull = cv2.convexHull(max(contours, key=cv2.contourArea))
            corners = cv2.approxPolyDP(hull, 5, True).reshape(-1, 2)
            if len(corners) != 4:
                raise RuntimeError("Could not track four screen corners.")
            left, right = np.split(corners[corners[:, 0].argsort()], 2)
            left = left[left[:, 1].argsort()]
            right = right[right[:, 1].argsort()]
            quad = np.float32([left[0], right[0], right[1], left[1]]) * 4
            # Cover the antialiased green boundary while staying inside the physical bezel.
            quad += np.float32([[-5, -5], [5, -5], [5, 5], [-5, 5]])
            if crop:
                margin = insert.shape[1] // 10
                insert = insert[:, margin:-margin]
            h, w = insert.shape[:2]
            src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
            x, y, width, height = cv2.boundingRect(quad)
            local_quad = quad - np.float32([x, y])
            transform = cv2.getPerspectiveTransform(src, local_quad)
            patch = cv2.warpPerspective(insert, transform, (width, height), borderMode=cv2.BORDER_REPLICATE)
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.fillConvexPoly(mask, local_quad.astype(np.int32), 255)
            cv2.copyTo(patch, mask, frame[y:y + height, x:x + width])
            encoder.stdin.write(memoryview(frame))
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg could not export the composite.")
    plate.release()
    ad.release()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sources", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--crop", action="store_true")
    args = parser.parse_args()
    cv2.setNumThreads(2)
    render(args.sources, args.output, args.crop)


if __name__ == "__main__":
    main()
