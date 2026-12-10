#!/usr/bin/env python3
"""CH07 V4 edit-mode pipeline: source audit -> scoped edit -> fidelity -> contract."""

from __future__ import annotations

import argparse
import json
import os
import sys

import deck_diff
import edit_pptx_v4
import result_contract
import science_ir

REQUIRED = ["presentation.pptx", "evidence.json", "slides_text.txt",
            "edit_trace.json", "deck_fidelity.json"]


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
    source = science_ir.audit_spec(spec, material, args.strict_numbers)
    science_ir.write_report(source, args.outdir)
    fidelity = None
    evidence = None
    edit_error = None
    if source["ok"]:
        try:
            edit_pptx_v4.apply_edits(spec, args.spec, args.outdir)
            fidelity = science_ir.load_json(os.path.join(args.outdir, "deck_fidelity.json"))
            evidence = science_ir.load_json(os.path.join(args.outdir, "evidence.json"))
        except ValueError as exc:
            edit_error = str(exc)
    checks = [
        {"name": "edit sources and numbers anchored", "pass": source["ok"],
         "measured": source["n_problems"]},
        {"name": "scoped edit executed", "pass": edit_error is None and evidence is not None,
         "measured": edit_error},
        {"name": "only requested slides changed; all other deck parts preserved",
         "pass": bool(fidelity and fidelity["all_pass"]),
         "measured": None if fidelity is None else fidelity["checks"]},
        {"name": "evidence covers every output slide",
         "pass": bool(evidence and evidence["n_slides"] == len(evidence["slides"]) and
                      all(item["source"] != "UNSPECIFIED" for item in evidence["slides"])),
         "measured": None if evidence is None else evidence["n_slides"]},
    ]
    preflight = {"case_id": spec.get("case_id"), "kind": "pptx_edit",
                 "all_pass": all(check["pass"] for check in checks), "checks": checks}
    dump(os.path.join(args.outdir, "preflight.json"), preflight)
    result = result_contract.assemble(spec, args.outdir, contract, preflight, REQUIRED)
    result["edit_verification"] = {"source_ok": source["ok"],
                                   "fidelity_all_pass": bool(fidelity and fidelity["all_pass"]),
                                   "changed_slides": [item["slide_index"] for item in spec.get("slides", [])]}
    dump(os.path.join(args.outdir, "result.json"), result)
    print(json.dumps({"status": result["status"], "source_ok": source["ok"],
                      "fidelity_all_pass": bool(fidelity and fidelity["all_pass"]),
                      "limits": result.get("limits")}, ensure_ascii=False))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[run_edit_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
