#!/usr/bin/env python3
"""CH05 V4 single-entry pipeline with real text-extent validation."""

from __future__ import annotations

import argparse
import json
import os
import sys

import abstract_checks
import render_abstract_v4
import result_contract
import science_ir
import validate_outputs

REQUIRED = ["figure.svg", "figure.png", "figure.pdf", "provenance.json", "text_fit.json"]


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
    source = abstract_checks.audit(spec, material, args.strict_numbers)
    science_ir.write_report(source, args.outdir)
    text_fit = None
    if source["ok"]:
        render_abstract_v4.render(spec, args.outdir)
        text_fit = science_ir.load_json(os.path.join(args.outdir, "text_fit.json"))
        validate_outputs.main([args.spec, args.outdir, "--kind", "abstract",
                               "--preflight", os.path.join(args.outdir, "preflight.json")])
        preflight = science_ir.load_json(os.path.join(args.outdir, "preflight.json"))
    else:
        preflight = {"case_id": spec.get("case_id"), "kind": "abstract", "checks": []}
    preflight["checks"].extend([
        {"name": "panel roles/order/content/source coverage", "pass": source["ok"],
         "measured": source["n_problems"]},
        {"name": "rendered text fits panel bounds at readable font",
         "pass": bool(text_fit and text_fit["all_pass"]),
         "measured": None if text_fit is None else {
             "n_text_blocks": text_fit["n_text_blocks"],
             "n_repaired": text_fit["n_repaired"],
             "min_font_pt": text_fit["min_font_pt"]}},
    ])
    preflight["all_pass"] = bool(source["ok"] and text_fit and text_fit["all_pass"] and
                                 all(check.get("pass") for check in preflight["checks"]))
    dump(os.path.join(args.outdir, "preflight.json"), preflight)
    result = result_contract.assemble(spec, args.outdir, contract, preflight, REQUIRED)
    result["abstract_verification"] = {"source_ok": source["ok"],
                                       "named": source.get("abstract_checks", []),
                                       "text_fit_all_pass": bool(text_fit and text_fit["all_pass"])}
    dump(os.path.join(args.outdir, "result.json"), result)
    print(json.dumps({"status": result["status"], "source_ok": source["ok"],
                      "text_fit_all_pass": bool(text_fit and text_fit["all_pass"]),
                      "limits": result.get("limits")}, ensure_ascii=False))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[run_abstract_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
