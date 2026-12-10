#!/usr/bin/env python3
"""Insert source-bound raster figures into existing template body regions.

A visual occupies an entire declared body placeholder; text and an image may not
silently share that region. The image is aspect-fit (never stretched), embedded
in the pptx, copied to the output assets directory, and given source alt text.
"""

from __future__ import annotations

import hashlib
import os
import shutil

from PIL import Image
from pptx.oxml.ns import qn

EMU_IN = 914400


def sha256_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path):
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def resolve_visual(slide_spec, base_dir):
    visual = slide_spec.get("visual")
    if visual is None:
        return None
    if not isinstance(visual, dict):
        raise ValueError("slide.visual must be an object")
    raw_path = str(visual.get("path", "") or "")
    source = str(visual.get("source", "") or "")
    if not raw_path:
        raise FileNotFoundError("slide.visual.path is required")
    if not source or source == "UNSPECIFIED":
        raise ValueError("slide.visual.source must identify the source figure")
    path = raw_path if os.path.isabs(raw_path) else os.path.join(base_dir, raw_path)
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise FileNotFoundError(f"visual file not found: {path}")
    if os.path.splitext(path)[1].lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("visual must be PNG/JPEG; convert vector sources explicitly first")
    return {**visual, "resolved_path": path, "source": source}


def insert_visual(slide, placeholder, visual, slide_index, outdir):
    """Aspect-fit an image inside placeholder and return a verifiable plan record."""
    with Image.open(visual["resolved_path"]) as image:
        pixel_w, pixel_h = image.size
        if pixel_w <= 0 or pixel_h <= 0:
            raise ValueError("visual has invalid pixel dimensions")
    box_w, box_h = int(placeholder.width), int(placeholder.height)
    if box_w <= 0 or box_h <= 0:
        raise ValueError("visual target placeholder has no usable geometry")
    scale = min(box_w / pixel_w, box_h / pixel_h)
    width, height = int(pixel_w * scale), int(pixel_h * scale)
    left = int(placeholder.left + (box_w - width) / 2)
    top = int(placeholder.top + (box_h - height) / 2)
    picture = slide.shapes.add_picture(visual["resolved_path"], left, top, width, height)
    picture.name = f"Source visual {slide_index}"
    nv = picture._element.find(qn("p:nvPicPr"))
    if nv is not None:
        c_nv_pr = nv.find(qn("p:cNvPr"))
        if c_nv_pr is not None:
            c_nv_pr.set("descr", visual["source"])
            caption = str(visual.get("caption", "") or "")
            if caption:
                c_nv_pr.set("title", caption[:250])
    if placeholder.has_text_frame:
        placeholder.text_frame.clear()
    assets = os.path.join(outdir, "assets")
    os.makedirs(assets, exist_ok=True)
    suffix = os.path.splitext(visual["resolved_path"])[1].lower()
    copied_name = f"slide_{slide_index:02d}_visual{suffix}"
    copied_path = os.path.join(assets, copied_name)
    shutil.copyfile(visual["resolved_path"], copied_path)
    return {
        "shape_name": picture.name,
        "target_idx": placeholder.placeholder_format.idx,
        "source": visual["source"],
        "caption": str(visual.get("caption", "") or ""),
        "source_path": visual["resolved_path"],
        "asset": os.path.join("assets", copied_name).replace(os.sep, "/"),
        "source_sha256": sha256_file(visual["resolved_path"]),
        "pixel_size": [pixel_w, pixel_h],
        "box_emu": [int(placeholder.left), int(placeholder.top), box_w, box_h],
        "placed_emu": [left, top, width, height],
    }


def inspect_visual(slide, expected):
    """Re-read the saved picture; compare embedded bytes and target geometry."""
    found = [shape for shape in slide.shapes
             if not shape.is_placeholder and shape.name == expected["shape_name"]]
    problems = []
    record = {"shape_name": expected["shape_name"], "source": expected["source"],
              "asset": expected["asset"], "target_idx": expected["target_idx"]}
    if len(found) != 1:
        problems.append(f"expected one embedded visual, found {len(found)}")
        record.update({"pass": False, "problems": problems})
        return record
    shape = found[0]
    if not hasattr(shape, "image"):
        problems.append("named visual is not a picture")
    else:
        actual_hash = sha256_bytes(shape.image.blob)
        record["embedded_sha256"] = actual_hash
        if actual_hash != expected["source_sha256"]:
            problems.append("embedded image bytes differ from source image")
    left, top, width, height = expected["box_emu"]
    right, bottom = left + width, top + height
    actual = [int(shape.left), int(shape.top), int(shape.width), int(shape.height)]
    record["placed_emu"] = actual
    if shape.left < left or shape.top < top or shape.left + shape.width > right or shape.top + shape.height > bottom:
        problems.append("picture escapes its declared body region")
    if shape.width <= 0 or shape.height <= 0:
        problems.append("picture has non-positive dimensions")
    source_ratio = expected["pixel_size"][0] / expected["pixel_size"][1]
    placed_ratio = shape.width / shape.height
    record["aspect_ratio_error"] = abs(placed_ratio - source_ratio) / source_ratio
    if record["aspect_ratio_error"] > 0.002:
        problems.append("picture aspect ratio changed")
    record.update({"pass": not problems, "problems": problems})
    return record
