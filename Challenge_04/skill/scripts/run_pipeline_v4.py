#!/usr/bin/env python3
"""CH04 V4 single-entry pipeline.

source/interface/step audit -> layout-repaired render -> mechanical preflight
-> contract assembly. Semantic failures block rendering; layout failures block
`complete`. No status is inferred from file existence alone.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import ch04_checks
import render_schematic
import result_contract
import science_ir
import validate_outputs

REQUIRED = ["figure.svg", "figure.png", "figure.pdf", "provenance.json", "layout_audit.json"]


def dump(path, value):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(value, fh, ensure_ascii=False, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("spec")
    parser.add_argument("material")
    parser.add_argument("outdir")
    parser.add_argument("--contract")
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args(argv)
    spec = science_ir.load_json(args.spec)
    contract = science_ir.load_json(args.contract) if args.contract else None
    with open(args.material, encoding="utf-8-sig") as fh:
        material = fh.read()
    os.makedirs(args.outdir, exist_ok=True)

    source = ch04_checks.audit(spec, material, args.strict_numbers)
    science_ir.write_report(source, args.outdir)
    can_render = source["ok"]
    layout = None
    if can_render:
        render_schematic.render(spec, args.outdir)
        layout = science_ir.load_json(os.path.join(args.outdir, "layout_audit.json"))
        validate_outputs.main([args.spec, args.outdir, "--kind", "figure",
                               "--preflight", os.path.join(args.outdir, "preflight.json")])
        preflight = science_ir.load_json(os.path.join(args.outdir, "preflight.json"))
    else:
        preflight = {"case_id": spec.get("case_id"), "kind": "figure", "checks": []}
    preflight["checks"].extend([
        {"name": "source coverage/interface/direction/step semantics", "pass": source["ok"],
         "measured": source["n_problems"]},
        {"name": "node boxes non-overlapping and inside safe canvas",
         "pass": bool(layout and layout["all_pass"]),
         "measured": None if layout is None else {
             "iterations": layout["iterations"], "repaired": layout["repaired"],
             "overlaps": len(layout["overlaps"]),
             "boundary_violations": len(layout["boundary_violations"])}},
    ])
    preflight["all_pass"] = bool(can_render and layout and layout["all_pass"] and
                                 all(c.get("pass") for c in preflight["checks"]))
    dump(os.path.join(args.outdir, "preflight.json"), preflight)
    result = result_contract.assemble(spec, args.outdir, contract, preflight, REQUIRED)
    result["apparatus_checks"] = {"source_ok": source["ok"],
                                  "named": source.get("ch04_checks", []),
                                  "layout_all_pass": bool(layout and layout["all_pass"])}
    dump(os.path.join(args.outdir, "result.json"), result)
    print(json.dumps({"status": result["status"], "source_ok": source["ok"],
                      "layout_all_pass": bool(layout and layout["all_pass"]),
                      "limits": result.get("limits")}, ensure_ascii=False))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[run_pipeline_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
