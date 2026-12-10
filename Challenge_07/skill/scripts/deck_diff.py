#!/usr/bin/env python3
"""PPTX edit fidelity: requested slides may change; everything else must not."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import zipfile

from lxml import etree
from pptx import Presentation

STATIC_PREFIXES = ("ppt/theme/", "ppt/slideMasters/", "ppt/slideLayouts/",
                   "ppt/media/", "ppt/embeddings/")


def canonical_hash(payload):
    try:
        root = etree.fromstring(payload)
        payload = etree.tostring(root, method="c14n", with_comments=True)
    except etree.XMLSyntaxError:
        pass
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def slide_number(name):
    match = re.fullmatch(r"ppt/slides/(?:_rels/)?slide(\d+)\.xml(?:\.rels)?", name)
    return int(match.group(1)) if match else None


def package_signatures(path):
    slides = {}
    static = {}
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            number = slide_number(name)
            if number is not None:
                slides.setdefault(number, {})[name] = canonical_hash(archive.read(name))
            elif name.startswith(STATIC_PREFIXES) and not name.endswith("/"):
                static[name] = canonical_hash(archive.read(name))
    return slides, static


def geometry(prs):
    result = {}
    for index, slide in enumerate(prs.slides, 1):
        result[index] = [[shape.shape_id, int(shape.left), int(shape.top),
                          int(shape.width), int(shape.height), int(shape.shape_type)]
                         for shape in slide.shapes]
    return result


def audit(source_path, generated_path, expected_changed):
    expected_changed = sorted(set(int(index) for index in expected_changed))
    source_slides, source_static = package_signatures(source_path)
    generated_slides, generated_static = package_signatures(generated_path)
    source_prs, generated_prs = Presentation(source_path), Presentation(generated_path)
    count_same = len(source_prs.slides) == len(generated_prs.slides)
    changed = sorted(number for number in set(source_slides) & set(generated_slides)
                     if source_slides[number] != generated_slides[number])
    unchanged = [number for number in source_slides if number not in expected_changed]
    preserved = [number for number in unchanged
                 if source_slides.get(number) == generated_slides.get(number)]
    static_changed = sorted(name for name in set(source_static) | set(generated_static)
                            if source_static.get(name) != generated_static.get(name))
    geometry_same = geometry(source_prs) == geometry(generated_prs)
    checks = {
        "slide_count_preserved": {"pass": count_same,
                                  "source": len(source_prs.slides), "generated": len(generated_prs.slides)},
        "only_requested_slide_parts_changed": {"pass": set(changed) <= set(expected_changed),
                                               "changed": changed, "allowed": expected_changed},
        "unrequested_slides_canonically_identical": {
            "pass": len(preserved) == len(unchanged) and count_same,
            "required": unchanged, "preserved": preserved},
        "theme_master_layout_media_preserved": {"pass": not static_changed,
                                                "changed": static_changed},
        "shape_geometry_preserved_on_every_slide": {"pass": geometry_same},
    }
    return {"all_pass": all(item["pass"] for item in checks.values()),
            "source_sha256": sha256_file(source_path),
            "generated_sha256": sha256_file(generated_path),
            "expected_changed_slides": expected_changed, "checks": checks}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("generated")
    parser.add_argument("outdir")
    parser.add_argument("--changed", nargs="+", type=int, required=True)
    args = parser.parse_args(argv)
    report = audit(args.source, args.generated, args.changed)
    os.makedirs(args.outdir, exist_ok=True)
    with open(os.path.join(args.outdir, "deck_fidelity.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
