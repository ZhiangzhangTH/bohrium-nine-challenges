#!/usr/bin/env python3
"""science_ir.py — shared, dependency-free checks for source-bound scientific specs.

The checker deliberately separates mechanical evidence from scientific judgement:
passing means that references and graph structure are internally consistent, not
that an LLM judge would accept the science.

Public API:
    audit_spec(spec, material_text, strict_numbers=False) -> report dict
    write_report(report, outdir, filename="source_check.json") -> path

CLI:
    python science_ir.py SPEC MATERIAL OUTDIR [--strict-numbers]

Exit status: 0 = no errors, 1 = evidence/structure/coverage errors,
2 = invalid input. Empty material is never a vacuous pass when anchored items exist.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

NUMBER_RE = re.compile(r"(?<![A-Za-z_])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
ANCHORED_GROUPS = ("entities", "relationships", "panels", "slides", "claims")


def load_json(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def norm_text(value):
    return re.sub(r"\s+", "", str(value or ""))


def source_quote(item):
    """Accept either source: "quote" or source: {quote: ..., page: ...}."""
    src = item.get("source", "") if isinstance(item, dict) else ""
    if isinstance(src, dict):
        return str(src.get("quote") or src.get("text") or "").strip()
    return str(src or "").strip()


def source_locator(item):
    src = item.get("source", {}) if isinstance(item, dict) else {}
    if not isinstance(src, dict):
        return {}
    return {k: src[k] for k in ("page", "figure", "table", "section") if k in src}


def _item_id(group, index, item):
    return str(item.get("id") or item.get("title") or item.get("from")
               or f"{group}[{index}]")


def iter_anchored_items(spec):
    for group in ANCHORED_GROUPS:
        items = spec.get(group, []) or []
        if not isinstance(items, list):
            continue
        for index, item in enumerate(items):
            if isinstance(item, dict):
                yield group, index, item


def _numeric_claims(spec):
    """Yield numbers only from scientific prose, not ids, labels or page numbers."""
    for panel in spec.get("panels", []) or []:
        if isinstance(panel, dict):
            for point in panel.get("points", []) or []:
                yield str(point), panel.get("source")
    for slide in spec.get("slides", []) or []:
        if isinstance(slide, dict):
            for key in ("points", "bullets"):
                for point in slide.get(key, []) or []:
                    yield str(point), slide.get("source")
            if slide.get("takeaway"):
                yield str(slide["takeaway"]), slide.get("source")
    for claim in spec.get("claims", []) or []:
        if isinstance(claim, dict) and claim.get("text"):
            yield str(claim["text"]), claim.get("source")


def _coverage(spec):
    """Check an optional source_inventory against ids explicitly used in the spec.

    source_inventory entries: {id, label, source, required}. The agent builds this
    inventory from the material; used_ids records which inventory entries were
    actually included. This makes omissions visible without pretending that a
    regex can understand scientific salience.
    """
    inventory = spec.get("source_inventory", []) or []
    if not isinstance(inventory, list) or not inventory:
        return {"available": False}
    used = {str(x) for x in spec.get("used_source_ids", []) or []}
    required = [x for x in inventory if isinstance(x, dict) and x.get("required", True)]
    required_ids = {str(x.get("id") or x.get("label")) for x in required}
    missing = sorted(required_ids - used)
    return {
        "available": True,
        "required": len(required_ids),
        "used": len(required_ids & used),
        "missing": missing,
        "coverage": ((len(required_ids) - len(missing)) / len(required_ids)
                     if required_ids else None),
    }


def audit_spec(spec, material_text, strict_numbers=False):
    if not isinstance(spec, dict):
        raise ValueError("spec must be a JSON object")
    errors, warnings = [], []
    material = str(material_text or "")
    material_norm = norm_text(material)
    anchored = list(iter_anchored_items(spec))

    if anchored and not material.strip():
        errors.append({"type": "empty_material",
                       "detail": f"{len(anchored)} anchored items but material is empty"})

    for group, index, item in anchored:
        iid = _item_id(group, index, item)
        quote = source_quote(item)
        if not quote or quote.upper() == "UNSPECIFIED":
            errors.append({"type": "missing_source", "group": group, "id": iid})
        elif material.strip() and norm_text(quote) not in material_norm:
            errors.append({"type": "source_not_found", "group": group,
                           "id": iid, "quote": quote[:240]})

    entities = spec.get("entities", []) or []
    ids, duplicates = set(), set()
    if isinstance(entities, list):
        for entity in entities:
            if not isinstance(entity, dict):
                errors.append({"type": "invalid_entity", "detail": str(entity)[:120]})
                continue
            eid = entity.get("id")
            if not eid:
                errors.append({"type": "missing_entity_id"})
            elif str(eid) in ids:
                duplicates.add(str(eid))
            ids.add(str(eid))
    for eid in sorted(duplicates):
        errors.append({"type": "duplicate_entity_id", "id": eid})

    relationships = spec.get("relationships", []) or []
    if isinstance(relationships, list):
        for index, rel in enumerate(relationships):
            if not isinstance(rel, dict):
                errors.append({"type": "invalid_relationship", "index": index})
                continue
            for endpoint in ("from", "to"):
                value = rel.get(endpoint)
                if not value:
                    errors.append({"type": "missing_endpoint", "index": index,
                                   "endpoint": endpoint})
                elif entities and str(value) not in ids:
                    errors.append({"type": "unknown_entity", "index": index,
                                   "endpoint": endpoint, "id": str(value)})
            if rel.get("from") and rel.get("from") == rel.get("to"):
                warnings.append({"type": "self_relationship", "index": index})

    n_numbers, bad_numbers = 0, []
    for text, source in _numeric_claims(spec):
        for token in NUMBER_RE.findall(text):
            n_numbers += 1
            if material.strip() and norm_text(token) not in material_norm:
                bad_numbers.append({"text": text[:200], "number": token})
    if strict_numbers and bad_numbers:
        for item in bad_numbers:
            errors.append({"type": "number_not_in_material", **item})

    coverage = _coverage(spec)
    if coverage.get("missing"):
        for missing_id in coverage["missing"]:
            errors.append({"type": "required_source_omitted", "id": missing_id})

    return {
        "case_id": spec.get("case_id"),
        "all_anchored": not any(e["type"] in {
            "empty_material", "missing_source", "source_not_found"} for e in errors),
        "structure_valid": not any(e["type"] in {
            "invalid_entity", "missing_entity_id", "duplicate_entity_id",
            "invalid_relationship", "missing_endpoint", "unknown_entity"} for e in errors),
        "numbers_all_anchored": not bad_numbers,
        "strict_numbers": bool(strict_numbers),
        "n_anchored_items": len(anchored),
        "n_numbers": n_numbers,
        "numbers_unanchored": bad_numbers,
        "coverage": coverage,
        "errors": errors,
        "warnings": warnings,
        "n_problems": len(errors),
        "ok": not errors,
        "note": "Mechanical evidence/structure checks only; not scientific certification.",
    }


def write_report(report, outdir, filename="source_check.json"):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, filename)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return path


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("material")
    ap.add_argument("outdir")
    ap.add_argument("--strict-numbers", action="store_true")
    args = ap.parse_args(argv)
    try:
        spec = load_json(args.spec)
        material = ""
        if os.path.isfile(args.material):
            with open(args.material, encoding="utf-8-sig") as fh:
                material = fh.read()
        report = audit_spec(spec, material, args.strict_numbers)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[science_ir] invalid input: {exc}", file=sys.stderr)
        return 2
    write_report(report, args.outdir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
