#!/usr/bin/env python3
"""Render a scene and report programmatic task requirements as JSON."""

from __future__ import annotations

import argparse
import json
from math import hypot
from pathlib import Path

from l2d_scene import (
    PlacedLayer,
    SceneError,
    canvas_size,
    evaluate_requirements,
    load_task,
    parse_scene,
    prepare_layers,
    read_json,
    render_prepared,
    visibility,
)


Bounds = tuple[int, int, int, int]


def placed_bounds(layer: PlacedLayer) -> Bounds:
    left, top, right, bottom = layer.image.getchannel("A").getbbox()
    return left + layer.left, top + layer.top, right + layer.left, bottom + layer.top


def gap(first: Bounds, second: Bounds) -> float:
    left, top, right, bottom = first
    other_left, other_top, other_right, other_bottom = second
    return hypot(max(0, other_left - right, left - other_right),
                 max(0, other_top - bottom, top - other_bottom))


def evaluate_pairings(pairings, bounds):
    outcomes = []
    for pairing in pairings:
        anchors = pairing["links"].values()
        for member, expected in pairing["links"].items():
            distances = {anchor: gap(bounds[member], bounds[anchor]) for anchor in anchors
                         if member in bounds and anchor in bounds}
            expected_gap = distances.get(expected)
            other_gaps = [distance for anchor, distance in distances.items() if anchor != expected]
            passed = (expected_gap is not None and expected_gap <= pairing["max_gap"]
                      and all(expected_gap + pairing["min_gap_margin"] <= other for other in other_gaps))
            outcomes.append({
                "id": f"{pairing['id']}-{member}",
                "type": "nearest_group_member",
                "asset_id": member,
                "expected_anchor": expected,
                "max_gap": pairing["max_gap"],
                "min_gap_margin": pairing["min_gap_margin"],
                "gaps": {anchor: round(distance, 2) for anchor, distance in distances.items()},
                "passed": passed,
            })
    return outcomes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_dir", type=Path)
    parser.add_argument("scene", type=Path)
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="optional rendered PNG path")
    args = parser.parse_args()
    task, assets = load_task(args.task_dir)
    width, height = canvas_size(task)
    config = read_json(args.requirements)
    requirements = config["requirements"]
    if not requirements:
        raise ValueError("verifier requirements must not be empty")
    try:
        _, background, scene_layers = parse_scene(args.scene, task, assets)
        prepared = prepare_layers(scene_layers, assets)
    except SceneError as exc:
        print(json.dumps({"passed": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 3

    image = render_prepared(task, prepared, background)
    stats = visibility(prepared, width, height)
    outcomes = evaluate_requirements(requirements, stats)
    bounds: dict[str, Bounds] = {}
    for outcome in outcomes:
        asset_id = outcome["asset_id"]
        occurrences = stats.get(asset_id, [])
        layer = prepared[occurrences[0]["layer_index"]] if len(occurrences) == 1 else None
        scaled_height = layer.scaled_height if layer is not None else 0
        outcome.update(occurrences=len(occurrences), scaled_height=scaled_height,
                       passed=outcome["passed"] and scaled_height >= outcome["min_height"])
        if outcome["passed"] and layer is not None:
            bounds[asset_id] = placed_bounds(layer)
    outcomes.extend(evaluate_pairings(config["pairings"], bounds))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        image.save(args.output)
    result = {
        "task_id": task["task_id"],
        "passed": all(item["passed"] for item in outcomes),
        "requirements": outcomes,
        "asset_visibility": stats,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
