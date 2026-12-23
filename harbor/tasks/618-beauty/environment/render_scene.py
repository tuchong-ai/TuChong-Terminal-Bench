#!/usr/bin/env python3
# Synced by tools/sync_scene_runtime.py from scene_runtime/.
"""Render a Layer2Design scene JSON into a PNG."""

from __future__ import annotations

import argparse
from pathlib import Path

from l2d_scene import SceneError, for_canvas, load_task, parse_scene, prepare_layers, render_prepared


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_dir", type=Path)
    parser.add_argument("scene", help="scene JSON path")
    parser.add_argument("output", type=Path, help="output PNG path")
    parser.add_argument("--variant", help="canvas name for a task with multiple outputs")
    parser.add_argument("legacy_output", nargs="?", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()

    scene, output = Path(args.scene), args.output
    variant = args.variant
    if args.legacy_output is not None:
        if variant is not None:
            parser.error("provide the canvas variant only once")
        # Keep the legacy TASK_DIR VARIANT SCENE OUTPUT invocation usable.
        variant, scene, output = args.scene, output, args.legacy_output

    try:
        task, assets = load_task(args.task_dir.resolve())
        task = for_canvas(task, variant)
        _, background, layers = parse_scene(scene.resolve(), task, assets)
        image = render_prepared(task, prepare_layers(layers, assets), background)
        output.parent.mkdir(parents=True, exist_ok=True)
        image.save(output)
    except (SceneError, OSError) as exc:
        print(f"error: {exc}")
        return 2

    print(f"rendered {output} ({image.width}x{image.height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
