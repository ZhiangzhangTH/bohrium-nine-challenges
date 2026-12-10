#!/usr/bin/env python3
"""Shared CH01/CH03 V4 single-entry pipeline."""

from __future__ import annotations

import argparse
import json
import os
import sys

import render_schematic_v4
import result_contract
import schematic_checks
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
    parser.add_argument("--profile", choices=["generic", "mechanism"], default="generic")
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args(argv)
    spec = science_ir.load_json(args.spec)
    contract = science_ir.load_json(args.contract) if args.contract else None
    with open(args.material, encoding="utf-8-sig") as fh:
        material = fh.read()
    os.makedirs(args.outdir, exist_ok=True)

    source = schematic_checks.audit(spec, material, args.strict_numbers, args.profile)
    science_ir.write_report(source, args.outdir)
    layout = None
    if source["ok"]:
        render_schematic_v4.render(spec, args.outdir)
        layout = science_ir.load_json(os.path.join(args.outdir, "layout_audit.json"))
        validate_outputs.main([args.spec, args.outdir, "--kind", "figure",
                               "--preflight", os.path.join(args.outdir, "preflight.json")])
        preflight = science_ir.load_json(os.path.join(args.outdir, "preflight.json"))
    else:
        preflight = {"case_id": spec.get("case_id"), "kind": "figure", "checks": []}
    preflight["checks"].extend([
        {"name": "source coverage and relation grammar", "pass": source["ok"],
         "measured": source["n_problems"]},
        {"name": "node boxes non-overlapping and inside safe canvas",
         "pass": bool(layout and layout["all_pass"]),
         "measured": None if layout is None else {
             "iterations": layout["iterations"], "repaired": layout["repaired"],
             "overlaps": len(layout["overlaps"])}},
    ])
    preflight["all_pass"] = bool(source["ok"] and layout and layout["all_pass"] and
                                 all(check.get("pass") for check in preflight["checks"]))
    dump(os.path.join(args.outdir, "preflight.json"), preflight)
    result = result_contract.assemble(spec, args.outdir, contract, preflight, REQUIRED)
    result["schematic_verification"] = {"source_ok": source["ok"],
                                        "named": source.get("schematic_checks", []),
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
        print(f"[run_schematic_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
