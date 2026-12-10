#!/usr/bin/env python3
"""result_contract.py — contract-first assembly of /app/output/result.json.

Unlike the legacy assembler, this module does not treat a copied output_contract
block as proof of completion. Values must be supplied by the executing agent in
spec.contract_values (preferred) or at the spec root. Every required key receives
an explicit coverage record and is mirrored at the result root.

CLI:
  python result_contract.py SPEC OUTDIR [--contract CASE_JSON]
      [--preflight PREFLIGHT_JSON] [--required NAME ...]
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from science_ir import load_json


def contract_entries(contract):
    """Return [(key, expected_description)] for dict or list contract shapes."""
    if not contract:
        return []
    oc = contract.get("output_contract", contract) if isinstance(contract, dict) else contract
    if isinstance(oc, dict):
        return [(str(k), oc[k]) for k in oc]
    if isinstance(oc, list):
        entries = []
        for i, item in enumerate(oc):
            if isinstance(item, str):
                entries.append((item, None))
            elif isinstance(item, dict):
                key = item.get("name") or item.get("key") or item.get("field")
                if key:
                    entries.append((str(key), item))
                else:
                    entries.append((f"contract_item_{i + 1}", item))
        return entries
    return []


def _supplied(spec, key):
    values = spec.get("contract_values", {})
    if isinstance(values, dict) and key in values:
        return values[key], "contract_values"
    if key in spec and key not in {"output_contract", "case_id"}:
        return spec[key], "spec_root"
    return None, "missing"


def _missing_value(value):
    return value is None or value == "" or value == [] or value == {}


def assemble(spec, outdir, contract=None, preflight=None, required_files=()):
    if preflight is None:
        candidate = os.path.join(outdir, "preflight.json")
        if os.path.isfile(candidate):
            preflight = load_json(candidate)
    entries = contract_entries(contract or spec.get("output_contract"))
    coverage, missing_keys = [], []
    result = {
        "case_id": spec.get("case_id") or (contract or {}).get("case_id"),
        "status": "partial",
        "files": {},
        "verification": list((preflight or {}).get("checks", [])),
        "uncertainty": spec.get("uncertainty", []),
        "missing_information": list(spec.get("missing_information", [])),
        "change_records": spec.get("change_records", []),
    }

    for key, expected in entries:
        value, origin = _supplied(spec, key)
        present = not _missing_value(value)
        if not present:
            missing_keys.append(key)
        result[key] = value
        coverage.append({"key": key, "present": present, "value_source": origin,
                         "expected": expected})

    required_missing = []
    for name in required_files:
        path = name if os.path.isabs(name) else os.path.join(outdir, name)
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            result["files"][name] = {"path": os.path.basename(path),
                                     "bytes": os.path.getsize(path)}
        else:
            required_missing.append(name)
    for name in ("result.json", "source_check.json", "preflight.json", "evidence.json",
                 "provenance.json", "pipeline_report.json"):
        path = os.path.join(outdir, name)
        if os.path.isfile(path) and name not in result["files"]:
            result["files"][name] = {"path": name, "bytes": os.path.getsize(path)}

    checks = result["verification"]
    checks_pass = bool(checks) and all(c.get("pass") is True for c in checks
                                      if isinstance(c, dict))
    if preflight and "all_pass" in preflight:
        checks_pass = bool(preflight["all_pass"])

    source_path = os.path.join(outdir, "source_check.json")
    source_required = any(spec.get(group) for group in
                          ("entities", "relationships", "panels", "slides", "claims"))
    source_ok = not source_required
    if os.path.isfile(source_path):
        source = load_json(source_path)
        source_ok = bool(source.get("ok", source.get("all_anchored", False)))

    limits = []
    if missing_keys:
        limits.append("missing contract values: " + ", ".join(missing_keys))
    if required_missing:
        limits.append("missing/empty required files: " + ", ".join(required_missing))
    if not checks_pass:
        limits.append("verification is absent or has failed checks")
    if not source_ok:
        limits.append("source audit failed")
    if result["missing_information"]:
        limits.append(f"{len(result['missing_information'])} missing-information item(s)")

    complete = (not missing_keys and not required_missing and checks_pass and source_ok
                and not result["missing_information"])
    result["status"] = "complete" if complete else "partial"
    result["contract_coverage"] = coverage
    if any(key == "limits" for key, _ in entries):
        # A contract may itself define a `limits` value. Do not overwrite that
        # mirrored value with the assembler's internal status diagnostics.
        supplied, origin = _supplied(spec, "limits")
        result["status_reasons"] = limits
        if origin == "missing":
            result["limits"] = limits
    else:
        result["limits"] = limits
    result["output_contract"] = (contract or {}).get(
        "output_contract", spec.get("output_contract", {}))
    return result


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("outdir")
    ap.add_argument("--contract")
    ap.add_argument("--preflight")
    ap.add_argument("--required", nargs="*", default=[])
    args = ap.parse_args(argv)
    try:
        spec = load_json(args.spec)
        contract = load_json(args.contract) if args.contract else None
        preflight = load_json(args.preflight) if args.preflight else None
        if not preflight:
            candidate = os.path.join(args.outdir, "preflight.json")
            preflight = load_json(candidate) if os.path.isfile(candidate) else None
        result = assemble(spec, args.outdir, contract, preflight, args.required)
        os.makedirs(args.outdir, exist_ok=True)
        with open(os.path.join(args.outdir, "result.json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[result_contract] invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
