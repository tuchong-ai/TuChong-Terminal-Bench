#!/usr/bin/env python3
# Synced by tools/sync_scene_runtime.py from scene_runtime/.
"""Load, render, and validate Layer2Design scene files."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from scene_operations import edit_placed, edit_source, parse_edits


MAX_SCENE_BYTES = 2_000_000


class SceneError(ValueError):
    """Raised when a task or scene cannot be rendered safely."""


@dataclass(frozen=True)
class Asset:
    asset_id: str
    path: Path
    description: str
    kind: str
    text: str | None
    language: str | None


@dataclass
class PlacedLayer:
    asset: Asset
    image: Image.Image
    left: int
    top: int
    scaled_height: int


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise SceneError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise SceneError(f"JSON root must be an object: {path}")
    return value


def load_task(task_dir: Path) -> tuple[dict[str, Any], dict[str, Asset]]:
    input_dir = task_dir / "input"
    task = read_json(input_dir / "task.json")
    assets_data = read_json(input_dir / "assets.json")
    assets: dict[str, Asset] = {}
    for item in assets_data.get("assets", []):
        if not isinstance(item, dict):
            raise SceneError("each asset entry must be an object")
        asset_id = item.get("id")
        filename = item.get("file")
        if not isinstance(asset_id, str) or not isinstance(filename, str):
            raise SceneError("asset entries require string id and file")
        if asset_id in assets:
            raise SceneError(f"duplicate asset id: {asset_id}")
        path = input_dir / "assets" / filename
        if not path.is_file():
            raise SceneError(f"asset file does not exist: {path}")
        assets[asset_id] = Asset(
            asset_id=asset_id,
            path=path,
            description=str(item.get("description", "")),
            kind=str(item.get("kind", "image")),
            text=item.get("text") if isinstance(item.get("text"), str) else None,
            language=item.get("language") if isinstance(item.get("language"), str) else None,
        )
    if not assets:
        raise SceneError("assets.json does not contain assets")
    return task, assets


def canvas_size(task: dict[str, Any]) -> tuple[int, int]:
    canvas = task.get("canvas")
    if not isinstance(canvas, dict):
        raise SceneError("task.json requires a canvas object")
    width, height = canvas.get("width"), canvas.get("height")
    if not isinstance(width, int) or not isinstance(height, int) or width <= 0 or height <= 0:
        raise SceneError("canvas width and height must be positive integers")
    return width, height


def _number(value: Any, name: str) -> float:
    if type(value) not in (int, float) or not -1e9 <= value <= 1e9 or not math.isfinite(value):
        raise SceneError(f"{name} must be a finite number")
    return float(value)


def parse_scene(scene_path: Path, task: dict[str, Any], assets: dict[str, Asset]) -> tuple[str, str, list[dict[str, Any]]]:
    try:
        with scene_path.open('rb') as handle:
            if len(handle.read(MAX_SCENE_BYTES + 1)) > MAX_SCENE_BYTES:
                raise SceneError('scene JSON exceeds 2 MB (2,000,000 bytes)')
    except OSError as exc:
        raise SceneError('scene.json is missing or unreadable') from exc
    scene = read_json(scene_path)
    task_id = scene.get("task_id")
    if task_id != task.get("task_id"):
        raise SceneError(f"scene task_id {task_id!r} does not match task {task.get('task_id')!r}")
    background = scene.get("background", task.get("canvas", {}).get("background", "#000000"))
    if not isinstance(background, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", background):
        raise SceneError("background must be an opaque #RRGGBB color")
    layers = scene.get("layers")
    if not isinstance(layers, list) or not layers:
        raise SceneError("layers must be a non-empty array")
    if len(layers) > 128:
        raise SceneError("layers contains more than 128 entries")
    checked: list[dict[str, Any]] = []
    width, height = canvas_size(task)
    for index, layer in enumerate(layers):
        if not isinstance(layer, dict):
            raise SceneError(f"layers[{index}] must be an object")
        asset_id = layer.get("asset_id")
        if not isinstance(asset_id, str) or asset_id not in assets:
            raise SceneError(f"layers[{index}] references unknown asset {asset_id!r}")
        x = _number(layer.get("x"), f"layers[{index}].x")
        y = _number(layer.get("y"), f"layers[{index}].y")
        scale = _number(layer.get("scale"), f"layers[{index}].scale")
        rotation = _number(layer.get("rotation", 0), f"layers[{index}].rotation")
        if not 0.02 <= scale <= 8:
            raise SceneError(f"layers[{index}].scale must be between 0.02 and 8")
        if not -360 <= rotation <= 360:
            raise SceneError(f"layers[{index}].rotation must be between -360 and 360")
        if not -2 * width <= x <= 3 * width or not -2 * height <= y <= 3 * height:
            raise SceneError(f"layers[{index}] center is too far outside the canvas")
        edits = parse_edits(layer, (width, height), SceneError)
        checked.append({"asset_id": asset_id, "x": x, "y": y, "scale": scale, "rotation": rotation, **edits})
    return task_id, background, checked


def asset_content(asset: Asset) -> Image.Image:
    try:
        with Image.open(asset.path) as source:
            image = source.convert("RGBA")
    except OSError as exc:
        raise SceneError(f"cannot open asset {asset.asset_id}: {exc}") from exc
    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        raise SceneError(f"asset {asset.asset_id} has no visible pixels")
    return image.crop(bbox)


def for_canvas(task: dict[str, Any], variant: str | None) -> dict[str, Any]:
    """Select the declared canvas for a single output or a named variant."""
    canvases = task.get("canvases")
    if canvases is None:
        if variant is not None:
            raise SceneError("this task uses a single canvas and accepts no variant")
        return task
    if variant not in canvases:
        available = ", ".join(canvases)
        raise SceneError(f"choose a canvas variant from: {available}")
    return {**task, "canvas": canvases[variant]}


def transform_source(content: Image.Image, item: dict[str, Any]) -> tuple[Image.Image, int]:
    scale = item["scale"]
    size = (max(1, round(content.width * scale)), max(1, round(content.height * scale)))
    if max(size) > 4096:
        raise SceneError("scaled asset dimension exceeds 4096 pixels")
    scaled = content.resize(size, Image.Resampling.LANCZOS)
    rotated = scaled.rotate(-item["rotation"], expand=True, resample=Image.Resampling.BICUBIC)
    return rotated, scaled.height


def prepare_layers(scene_layers: list[dict[str, Any]], assets: dict[str, Asset]) -> list[PlacedLayer]:
    prepared: list[PlacedLayer] = []
    remaining_pixels = 32_000_000
    for item in scene_layers:
        asset = assets[item["asset_id"]]
        content = edit_source(asset_content(asset), item, SceneError)
        image, scaled_height = transform_source(content, item)
        remaining_pixels -= image.width * image.height
        if remaining_pixels < 0:
            raise SceneError("combined transformed layer area exceeds 32000000 pixels")
        left = round(item["x"] - image.width / 2)
        top = round(item["y"] - image.height / 2)
        if "mask" in item or "opacity" in item:
            image = edit_placed(image, item, left, top)
        prepared.append(PlacedLayer(asset, image, left, top, scaled_height))
    return prepared


def render_prepared(task: dict[str, Any], prepared: list[PlacedLayer], background: str) -> Image.Image:
    width, height = canvas_size(task)
    try:
        result = Image.new("RGBA", (width, height), background)
    except ValueError as exc:
        raise SceneError(f"invalid background color {background!r}") from exc
    for layer in prepared:
        result.alpha_composite(layer.image, (layer.left, layer.top))
    return result


def visibility(prepared: list[PlacedLayer], width: int, height: int) -> dict[str, list[dict[str, Any]]]:
    """Return visible and total alpha area for each asset occurrence."""
    transmittance = np.ones((height, width), dtype=np.float32)
    result: dict[str, list[dict[str, Any]]] = {}
    for index in range(len(prepared) - 1, -1, -1):
        layer = prepared[index]
        alpha = np.asarray(layer.image.getchannel("A"), dtype=np.float32) / 255.0
        total = float(alpha.sum(dtype=np.float64))
        left, top = max(0, layer.left), max(0, layer.top)
        right = min(width, layer.left + layer.image.width)
        bottom = min(height, layer.top + layer.image.height)
        visible = 0.0
        if left < right and top < bottom:
            cropped = alpha[top - layer.top:bottom - layer.top, left - layer.left:right - layer.left]
            above = transmittance[top:bottom, left:right]
            visible = float((cropped * above).sum(dtype=np.float64))
            above *= 1.0 - cropped
        result.setdefault(layer.asset.asset_id, []).append({
            "layer_index": index,
            "total_alpha": total,
            "visible_pixels": visible,
            "visible_ratio": visible / total if total else 0.0,
        })
    return result


def evaluate_requirements(requirements: list[dict[str, Any]], stats: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    outcomes: list[dict[str, Any]] = []
    for requirement in requirements:
        req_type = requirement["type"]
        if req_type == "asset_visible":
            asset_ids = [requirement["asset_id"]]
        elif req_type == "at_least_one_visible":
            asset_ids = requirement["asset_ids"]
        else:
            raise SceneError(f"unsupported requirement type {req_type!r}")
        min_ratio = requirement["min_visible_ratio"]
        min_pixels = requirement["min_visible_pixels"]
        candidates = {asset_id: stats.get(asset_id, []) for asset_id in asset_ids}
        passed = any(
            item["visible_ratio"] >= min_ratio and item["visible_pixels"] >= min_pixels
            for occurrences in candidates.values()
            for item in occurrences
        )
        outcomes.append({**requirement, "passed": passed, "candidates": candidates})
    return outcomes
