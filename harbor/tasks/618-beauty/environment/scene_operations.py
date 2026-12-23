# Synced by tools/sync_scene_runtime.py from scene_runtime/.
"""Optional image edits for Layer2Design scene protocol v2."""

import re

from PIL import Image, ImageChops, ImageDraw


def _box(value, name, error):
    if (not isinstance(value, list) or len(value) != 4
            or any(type(part) is not int for part in value)):
        raise error(f"{name} must be [left, top, width, height] in integer pixels")
    if min(value[:2]) < 0 or min(value[2:]) < 1:
        raise error(f"{name} requires nonnegative origin and positive size")
    return value


def parse_edits(layer, canvas, error):
    edits = {}
    if "crop" in layer:
        edits["crop"] = _box(layer["crop"], "crop", error)
    if "mask" in layer:
        mask = layer["mask"]
        if not isinstance(mask, dict) or mask.get("shape") not in ("rect", "ellipse"):
            raise error("mask shape must be rect or ellipse")
        box = _box(mask.get("box"), "mask.box", error)
        x, y, width, height = box
        if x + width > canvas[0] or y + height > canvas[1]:
            raise error("mask must fit inside the canvas")
        edits["mask"] = {"shape": mask["shape"], "box": box}
    if "flip_x" in layer:
        if type(layer["flip_x"]) is not bool:
            raise error("flip_x must be a boolean")
        edits["flip_x"] = layer["flip_x"]
    if "opacity" in layer:
        opacity = layer["opacity"]
        if type(opacity) not in (float, int) or not 0 <= opacity <= 1:
            raise error("opacity must be a number from 0 to 1")
        edits["opacity"] = opacity
    if "tint" in layer:
        tint = layer["tint"]
        if not isinstance(tint, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", tint):
            raise error("tint must be a #RRGGBB color")
        edits["tint"] = tint.upper()
    return edits


def edit_source(image, layer, error):
    if "crop" in layer:
        x, y, width, height = layer["crop"]
        if x + width > image.width or y + height > image.height:
            raise error("crop must fit inside the trimmed source")
        image = image.crop((x, y, x + width, y + height))
        if not image.getchannel("A").getbbox():
            raise error("crop contains no visible pixels")
    if layer.get("flip_x", False):
        image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if "tint" in layer:
        recolored = Image.new("RGBA", image.size, layer["tint"])
        recolored.putalpha(image.getchannel("A"))
        image = recolored
    return image


def edit_placed(image, layer, left, top):
    alpha = image.getchannel("A")
    if "mask" in layer:
        mask = layer["mask"]
        x, y, width, height = mask["box"]
        # Draw in the declared canvas rectangle so clipping the layer never rescales the mask.
        clip = Image.new("L", (width, height))
        draw = ImageDraw.Draw(clip)
        if mask["shape"] == "ellipse":
            draw.ellipse((0, 0, width - 1, height - 1), fill=255)
        else:
            draw.rectangle((0, 0, width - 1, height - 1), fill=255)
        local_clip = Image.new("L", image.size)
        local_clip.paste(clip, (x - left, y - top))
        alpha = ImageChops.multiply(alpha, local_clip)
    if "opacity" in layer:
        alpha = alpha.point([round(value * layer["opacity"]) for value in range(256)])
    image.putalpha(alpha)
    return image
