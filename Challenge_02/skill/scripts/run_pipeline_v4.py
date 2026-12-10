#!/usr/bin/env python3
"""CH02 V4 single-entry pipeline: source audit -> render -> artist audit -> contract."""

from __future__ import annotations

import argparse
import json
import os
import sys

import chart_audit
import render_chart
import result_contract
import science_ir
import validate_outputs

REQUIRED = ["figure.svg", "figure.png", "figure.pdf", "provenance.json",
            "render_manifest.json", "data_audit.json", "data_mapping_resolved.json"]


def dump(path, value):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(value, fh, ensure_ascii=False, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("spec")
    parser.add_argument("material")
    parser.add_argument("outdir")
    parser.add_argument("--contract")
    args = parser.parse_args(argv)
    spec = science_ir.load_json(args.spec)
    contract = science_ir.load_json(args.contract) if args.contract else None
    with open(args.material, encoding="utf-8-sig") as fh:
        material = fh.read()
    os.makedirs(args.outdir, exist_ok=True)

    source = science_ir.audit_spec(spec, material, strict_numbers=True)
    science_ir.write_report(source, args.outdir)
    data = chart_audit.run_audit(spec, args.spec, args.outdir, stage="source")
    can_render = source["ok"] and data["all_pass"]
    if can_render:
        render_chart.render(spec, args.outdir)
        data = chart_audit.run_audit(spec, args.spec, args.outdir, stage="full")
        validate_outputs.main([args.spec, args.outdir, "--kind", "chart",
                               "--preflight", os.path.join(args.outdir, "preflight.json")])
        preflight_path = os.path.join(args.outdir, "preflight.json")
        preflight = science_ir.load_json(preflight_path)
    else:
        preflight_path = os.path.join(args.outdir, "preflight.json")
        preflight = {"case_id": spec.get("case_id"), "kind": "chart", "checks": []}
    preflight["checks"].extend([
        {"name": "verbatim source and numeric anchoring", "pass": source["ok"],
         "measured": source["n_problems"]},
        {"name": "source-cell to artist data fidelity", "pass": data["all_pass"],
         "measured": {"stage": data["stage"], "status": data["status"],
                      "bindings": data["n_bindings"], "source_cells": data["n_source_cells"]}},
    ])
    preflight["all_pass"] = bool(can_render and data["all_pass"] and
                                 all(c.get("pass") for c in preflight["checks"]))
    dump(preflight_path, preflight)
    result = result_contract.assemble(spec, args.outdir, contract, preflight, REQUIRED)
    result["data_fidelity"] = {"all_pass": data["all_pass"], "stage": data["stage"],
                               "n_bindings": data["n_bindings"],
                               "n_source_cells": data["n_source_cells"],
                               "report": "data_audit.json"}
    dump(os.path.join(args.outdir, "result.json"), result)
    print(json.dumps({"status": result["status"], "data_stage": data["stage"],
                      "data_all_pass": data["all_pass"], "limits": result.get("limits")},
                     ensure_ascii=False))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[run_pipeline_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
