#!/usr/bin/env python3
"""CH05 V4 graphical-abstract source, panel and reading-order audit."""

from __future__ import annotations

import argparse
import json

import science_ir

ROLE_GROUPS = [
    ("question", {"问题", "背景", "背景与问题", "研究问题", "question", "background"}),
    ("method", {"方法", "实验方法", "研究方法", "method", "methods"}),
    ("result", {"结果", "量化结果", "核心结果", "result", "results"}),
    ("conclusion", {"结论", "展望", "结论与展望", "conclusion", "conclusions"}),
]


def audit(spec, material, strict_numbers=True):
    report = science_ir.audit_spec(spec, material, strict_numbers)

    def error(kind, **detail):
        report["errors"].append({"type": kind, **detail})

    panels = spec.get("panels")
    if not isinstance(panels, list) or not panels:
        error("empty_panels")
        panels = []
    if not isinstance(spec.get("source_inventory"), list) or not spec.get("source_inventory"):
        error("missing_source_inventory")
    else:
        material_norm = science_ir.norm_text(material)
        inventory_ids = set()
        for index, item in enumerate(spec["source_inventory"]):
            if not isinstance(item, dict):
                error("invalid_source_inventory_item", index=index)
                continue
            iid = item.get("id")
            if iid in inventory_ids:
                error("duplicate_inventory_id", id=iid)
            inventory_ids.add(iid)
            quote = science_ir.source_quote(item)
            if not quote:
                error("inventory_source_missing", id=iid)
            elif not material.strip() or science_ir.norm_text(quote) not in material_norm:
                error("inventory_source_not_found", id=iid)
        for iid in set(spec.get("used_source_ids", []) or []) - inventory_ids:
            error("unknown_source_id", id=iid)
    found_roles = []
    panel_ids = set()
    for index, panel in enumerate(panels):
        if not isinstance(panel, dict):
            error("invalid_panel", index=index)
            continue
        pid = panel.get("id")
        if not pid:
            error("missing_panel_id", index=index)
        elif str(pid) in panel_ids:
            error("duplicate_panel_id", id=pid)
        panel_ids.add(str(pid))
        role = str(panel.get("role", "")).strip()
        normalized = next((name for name, aliases in ROLE_GROUPS if role.lower() in aliases), None)
        if normalized is None:
            error("unknown_panel_role", index=index, role=role)
        else:
            found_roles.append((index, normalized))
        if not str(panel.get("title", "")).strip():
            error("missing_panel_title", index=index)
        points = panel.get("points")
        if not isinstance(points, list) or not points:
            error("empty_panel_points", index=index)
        elif len(points) > 4:
            error("panel_point_truncation_not_allowed", index=index, count=len(points))
        elif any(not isinstance(point, str) or not point.strip() for point in points):
            error("blank_panel_point", index=index)
    for _name, aliases in ROLE_GROUPS:
        canonical = _name
        if canonical not in {role for _, role in found_roles}:
            error("required_role_missing", role=canonical)
    ranks = [{name: rank for rank, (name, _aliases) in enumerate(ROLE_GROUPS)}[role]
             for _index, role in found_roles]
    if ranks != sorted(ranks):
        error("panel_reading_order_conflict", detail="question/method/result/conclusion order required")
    report["abstract_checks"] = [
        {"name": "four required panel roles", "pass": not any(
            e["type"] in {"required_role_missing", "unknown_panel_role"} for e in report["errors"])},
        {"name": "question-method-result-conclusion reading order", "pass": not any(
            e["type"] == "panel_reading_order_conflict" for e in report["errors"])},
        {"name": "complete non-truncated panel content", "pass": not any(
            e["type"] in {"empty_panels", "empty_panel_points", "blank_panel_point",
                          "panel_point_truncation_not_allowed", "missing_panel_title"}
            for e in report["errors"])},
        {"name": "source inventory available and used", "pass": not any(
            e["type"] in {"missing_source_inventory", "required_source_omitted"}
            for e in report["errors"])},
    ]
    report["ok"] = not report["errors"]
    report["n_problems"] = len(report["errors"])
    return report


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("spec")
    parser.add_argument("material")
    parser.add_argument("outdir")
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args(argv)
    spec = science_ir.load_json(args.spec)
    with open(args.material, encoding="utf-8-sig") as fh:
        material = fh.read()
    report = audit(spec, material, args.strict_numbers)
    science_ir.write_report(report, args.outdir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
