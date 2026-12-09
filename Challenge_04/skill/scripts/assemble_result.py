#!/usr/bin/env python3
"""assemble_result.py <spec.json> <outdir> [--contract contract.json]

Assemble a complete, contract-conformant /app/output/result.json.

The Round-1 weakness was that the model hand-wrote result.json and could drop
fields. This script centralises assembly: it reads the preflight result (which
reflects the ACTUAL files), the spec (case_id + any output_contract entries the
model filled from /input/case.json), and an optional contract.json, and emits a
result.json whose `status` is decided by validation, not optimism.

Outputs result.json with:
  case_id, status (complete|partial), files (real paths), verification
  (preflight checks), counts, and a passthrough `output_contract` block.
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def build(spec, outdir, contract=None):
    preflight_path = os.path.join(outdir, "preflight.json")
    preflight = load(preflight_path) if os.path.isfile(preflight_path) else {}
    source_check_path = os.path.join(outdir, "source_check.json")
    source_check = load(source_check_path) if os.path.isfile(source_check_path) else {}

    files = {}
    for name in ["figure.svg", "figure.png", "figure.pdf",
                 "presentation.pptx", "provenance.json", "evidence.json",
                 "paper.json", "preflight.json", "source_check.json"]:
        p = os.path.join(outdir, name)
        if os.path.isfile(p):
            files[name] = os.path.basename(p)

    provenance = {}
    if os.path.isfile(os.path.join(outdir, "provenance.json")):
        provenance = load(os.path.join(outdir, "provenance.json"))

    counts = {}
    if spec.get("panels"):
        counts["n_panels"] = len(spec["panels"])
    for k in ["n_entities", "n_relationships", "n_panels", "n_slides"]:
        if k in preflight:
            counts[k] = preflight[k]
        elif k in spec and k not in counts:
            counts[k] = spec[k]

    all_pass = bool(preflight.get("all_pass"))
    all_anchored = source_check.get("all_anchored", True) if source_check else True
    status = "complete" if (all_pass and all_anchored) else "partial"

    result = {
        "case_id": spec.get("case_id"),
        "status": status,
        "all_pass": all_pass,
        "all_anchored": all_anchored,
        "files": files,
        "counts": counts,
        "roles": [p.get("role") for p in spec.get("panels", [])],
        "layout": provenance.get("layout", {}),
        "truncated_panels": provenance.get("truncation", []),
        "verification": preflight.get("checks", []),
        "source_anchoring": source_check if source_check else {},
    }
    # passthrough of the model-filled output_contract block (from case.json)
    oc = contract.get("output_contract", {}) if contract else spec.get("output_contract", {})
    if oc:
        result["output_contract"] = oc

    if result["truncated_panels"]:
        result["notes"] = [
            f"{len(result['truncated_panels'])} panel(s) list more than 4 points; "
            "the extra points are NOT drawn (see truncated_panels)."
        ]
    if status != "complete":
        result["limits"] = (f"status is partial: all_pass={all_pass}, "
                            f"all_anchored={all_anchored}")

    return result


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("outdir")
    ap.add_argument("--contract", default=None)
    a = ap.parse_args(argv)
    spec = load(a.spec)
    contract = load(a.contract) if a.contract else None
    result = build(spec, a.outdir, contract)
    out = os.path.join(a.outdir, "result.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
