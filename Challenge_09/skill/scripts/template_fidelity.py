#!/usr/bin/env python3
"""Audit preservation of a real PowerPoint template after adaptation.

Compares canonical XML, not ZIP timestamps: theme, slide masters, slide layouts,
and every pre-existing slide (plus their relationships) must remain semantically
byte-equivalent. New slides may use those parts but may not rewrite them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import zipfile

from lxml import etree
from pptx import Presentation

PREFIXES = ("ppt/theme/", "ppt/slideMasters/", "ppt/slideLayouts/")


def canonical_hash(payload):
    try:
        root = etree.fromstring(payload)
        payload = etree.tostring(root, method="c14n", with_comments=True)
    except etree.XMLSyntaxError:
        pass
    return hashlib.sha256(payload).hexdigest()


def package_parts(path):
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        theme_parts = sorted(name for name in names
                             if name.startswith(PREFIXES) and name.endswith((".xml", ".rels")))
        slide_parts = sorted(name for name in names
                             if name.startswith("ppt/slides/")
                             and name.endswith((".xml", ".rels")))
        return {name: canonical_hash(archive.read(name)) for name in theme_parts + slide_parts}


def layout_signature(prs):
    result = []
    for master_index, master in enumerate(prs.slide_masters):
        for layout_index, layout in enumerate(master.slide_layouts):
            placeholders = []
            for shape in layout.placeholders:
                placeholders.append({
                    "idx": shape.placeholder_format.idx,
                    "type": str(shape.placeholder_format.type),
                    "name": shape.name,
                    "geometry": [int(shape.left), int(shape.top), int(shape.width), int(shape.height)],
                })
            result.append({"master_index": master_index, "layout_index": layout_index,
                           "master": master.name, "layout": layout.name,
                           "placeholders": sorted(placeholders, key=lambda item: item["idx"])})
    return result


def compare_part_sets(source, generated, predicate):
    source_names = {name for name in source if predicate(name)}
    generated_names = {name for name in generated if predicate(name)}
    missing = sorted(source_names - generated_names)
    changed = sorted(name for name in source_names & generated_names
                     if source[name] != generated[name])
    return {"source_parts": len(source_names), "missing": missing, "changed": changed,
            "pass": not missing and not changed}


def audit(template_path, generated_path):
    source = package_parts(template_path)
    generated = package_parts(generated_path)
    source_prs = Presentation(template_path)
    generated_prs = Presentation(generated_path)
    source_count = len(source_prs.slides)

    def original_slide_part(name):
        if not name.startswith("ppt/slides/"):
            return False
        stem = os.path.basename(name)
        if not stem.startswith("slide"):
            return False
        digits = "".join(ch for ch in stem if ch.isdigit())
        return bool(digits) and int(digits) <= source_count

    checks = {
        "page_size_preserved": {
            "pass": (source_prs.slide_width == generated_prs.slide_width and
                     source_prs.slide_height == generated_prs.slide_height),
            "source_emu": [int(source_prs.slide_width), int(source_prs.slide_height)],
            "generated_emu": [int(generated_prs.slide_width), int(generated_prs.slide_height)],
        },
        "layout_catalog_preserved": {
            "pass": layout_signature(source_prs) == layout_signature(generated_prs),
            "source_layout_count": len(layout_signature(source_prs)),
            "generated_layout_count": len(layout_signature(generated_prs)),
        },
        "theme_preserved": compare_part_sets(source, generated,
                                               lambda name: name.startswith("ppt/theme/")),
        "masters_preserved": compare_part_sets(source, generated,
                                                 lambda name: name.startswith("ppt/slideMasters/")),
        "layouts_preserved": compare_part_sets(source, generated,
                                                 lambda name: name.startswith("ppt/slideLayouts/")),
        "existing_slides_preserved": compare_part_sets(source, generated, original_slide_part),
    }
    checks["existing_slides_preserved"]["source_slide_count"] = source_count
    checks["existing_slides_preserved"]["generated_slide_count"] = len(generated_prs.slides)
    return {
        "template": os.path.basename(template_path),
        "generated": os.path.basename(generated_path),
        "method": "canonical XML part comparison plus page/layout signature comparison",
        "all_pass": all(check["pass"] for check in checks.values()),
        "checks": checks,
        "note": "This certifies template/object preservation, not scientific slide quality.",
    }


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("template")
    parser.add_argument("generated")
    parser.add_argument("outdir")
    args = parser.parse_args(argv)
    try:
        report = audit(os.path.abspath(args.template), os.path.abspath(args.generated))
    except (OSError, zipfile.BadZipFile, KeyError, ValueError) as exc:
        print(f"[template_fidelity] ERROR: {exc}", file=sys.stderr)
        return 2
    os.makedirs(args.outdir, exist_ok=True)
    path = os.path.join(args.outdir, "template_fidelity.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print(json.dumps({"report": path, "all_pass": report["all_pass"]},
                     ensure_ascii=False))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
