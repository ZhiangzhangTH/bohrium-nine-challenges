#!/usr/bin/env python3
"""verify_sources.py <spec.json> <source_material.txt> <outdir> [--strict-numbers]

Extraction->traceability checker.

Round-1 weakness: specs were hand-written, so the model's extraction quality
was never verified. This script checks that every entity/relationship/panel/
slide carries a NON-EMPTY source string and, when a source-material text file
is supplied, that the source reference actually appears in the material.

V3 addition: every number written into a panel's `points` must also appear
verbatim in the material (normalised, whitespace removed). This is the
mechanical guard against fabricated values in the figure. It is report-only by
default (so a figure using a derived value can still render) and becomes a
hard gate with `--strict-numbers`; SKILL.md recommends the strict flag for any
quantitative abstract.

It performs a mechanical check only: a passing check does not certify that the
extracted fact is scientifically correct, only that it is anchored. Outputs
source_check.json with per-element pass/fail + all_anchored summary.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def _norm(s):
    return re.sub(r"\s+", "", s or "")


def check(spec, material_text, outdir, strict_numbers=False):
    os.makedirs(outdir, exist_ok=True)
    material = _norm(material_text) if material_text else ""
    problems = []
    n_checked = 0

    for group, key in [("entities", "entities"),
                       ("relationships", "relationships"),
                       ("panels", "panels"),
                       ("slides", "slides")]:
        items = spec.get(key, [])
        for it in items:
            n_checked += 1
            src = str(it.get("source", "")).strip()
            eid = it.get("id") or it.get("title") or it.get("from", "?")
            if not src or src.upper() == "UNSPECIFIED":
                problems.append({"group": group, "id": str(eid),
                                 "problem": "missing/UNSPECIFIED source"})
                continue
            if material and _norm(src) not in material and src not in material:
                problems.append({"group": group, "id": str(eid),
                                 "problem": "source not found in material",
                                 "source": src})

    # --- numbers in panel points must exist in the material ------------------
    n_numbers = 0
    unanchored_numbers = []
    for p in spec.get("panels", []):
        for pt in p.get("points", []):
            for num in NUMBER_RE.findall(str(pt)):
                n_numbers += 1
                if material and num not in material:
                    unanchored_numbers.append({"panel": p.get("id"),
                                               "point": pt, "number": num})

    numbers_ok = len(unanchored_numbers) == 0
    report = {
        "case_id": spec.get("case_id"),
        "n_checked": n_checked,
        "n_problems": len(problems),
        "all_anchored": len(problems) == 0,
        "problems": problems,
        "n_numbers": n_numbers,
        "numbers_all_anchored": numbers_ok,
        "numbers_unanchored": unanchored_numbers,
        "strict_numbers": bool(strict_numbers),
        "note": ("mechanical anchoring check only; not scientific certification. "
                 "all_anchored covers source strings; numbers_all_anchored covers "
                 "numeric tokens in panel points."),
    }
    with open(os.path.join(outdir, "source_check.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return report


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("material"); ap.add_argument("outdir")
    ap.add_argument("--strict-numbers", action="store_true",
                    help="exit 1 when a number in points is absent from the material")
    a = ap.parse_args(argv)
    spec = load(a.spec)
    material = ""
    if os.path.isfile(a.material):
        with open(a.material, encoding="utf-8-sig") as fh:
            material = fh.read()
    report = check(spec, material, a.outdir, a.strict_numbers)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    ok = report["all_anchored"] and (report["numbers_all_anchored"] or not a.strict_numbers)
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
