#!/usr/bin/env python3
"""CH01/CH03 V4 source, relation-grammar and coverage audit."""

from __future__ import annotations

import argparse
import json

import science_ir

TYPE_CUES = {
    "activates": ("activat", "promot", "induc", "upregulat", "激活", "促进", "上调"),
    "inhibits": ("inhibit", "suppress", "repress", "downregulat", "block", "抑制", "阻遏", "下调", "阻断"),
    "binds": ("bind", "interact", "associat", "complex", "结合", "相互作用", "招募"),
    "phosphorylates": ("phosphorylat", "磷酸化"),
    "modifies": ("ubiquitin", "acetylat", "methylat", "modif", "oxidat", "泛素化", "乙酰化", "甲基化", "修饰", "氧化"),
    "transports": ("transport", "translocat", "import", "export", "转运", "转位", "入核", "出核"),
    "produces": ("produc", "generat", "生成", "产生", "催化"),
    "converts_to": ("convert", "转化", "生成"),
    "leads_to": ("lead", "随后", "然后", "之后", "进入", "步骤", "；"),
    "flows_to": ("flow", "流向", "进入", "出口", "入口"),
}
VAGUE_TYPES = {"related_to", "regulates", "affects", "interacts", "associated_with"}


def as_list(value):
    return value if isinstance(value, list) else []


def audit(spec, material, strict_numbers=False, profile="generic"):
    report = science_ir.audit_spec(spec, material, strict_numbers)
    warnings = []

    def error(kind, **detail):
        report["errors"].append({"type": kind, **detail})

    entities = as_list(spec.get("entities"))
    relationships = as_list(spec.get("relationships"))
    entity_by_id = {str(e.get("id")): e for e in entities}
    inventory = as_list(spec.get("source_inventory"))
    if not inventory or not isinstance(spec.get("source_inventory"), list):
        error("missing_source_inventory")
    inventory_ids = set()
    for index, item in enumerate(inventory):
        iid = item.get("id")
        if not iid:
            error("inventory_id_missing", index=index)
        elif iid in inventory_ids:
            error("duplicate_inventory_id", id=iid)
        inventory_ids.add(iid)
    used = as_list(spec.get("used_source_ids"))
    for iid in sorted(set(used) - inventory_ids):
        error("unknown_source_id", id=iid)

    actual_types = set()
    seen_edges = set()
    for index, rel in enumerate(relationships):
        rtype = str(rel.get("type", ""))
        actual_types.add(rtype)
        if not rtype or rtype in VAGUE_TYPES:
            error("vague_relationship_type", index=index, relation_type=rtype)
        edge = (rel.get("from"), rel.get("to"), rtype)
        if edge in seen_edges:
            error("duplicate_relationship", index=index, from_=edge[0], to=edge[1], relation_type=rtype)
        seen_edges.add(edge)
        if profile == "mechanism":
            target = entity_by_id.get(str(rel.get("to")), {})
            source = entity_by_id.get(str(rel.get("from")), {})
            if rtype == "transports" and target.get("kind") != "compartment" and source.get("kind") != "compartment":
                error("transport_without_compartment", index=index)
            if rtype == "activates" and target.get("kind") == "compartment":
                error("compartment_activation", index=index,
                      detail="translocation must not be encoded as compartment activation")
        if spec.get("semantic_policy", {}).get("type_cues") == "required":
            source = science_ir.norm_text(str(rel.get("source", ""))).lower()
            cues = TYPE_CUES.get(rtype)
            if cues and not any(cue.lower() in source for cue in cues):
                error("relationship_type_evidence_mismatch", index=index, relation_type=rtype)

    legend = spec.get("legend", {})
    if not isinstance(legend, dict):
        error("legend_not_mapping")
    else:
        for rtype in sorted(actual_types - set(legend)):
            error("legend_type_missing", relation_type=rtype)
        for rtype in sorted(set(legend) - actual_types):
            error("legend_type_unused", relation_type=rtype)

    connected = {str(rel.get("from")) for rel in relationships} | {str(rel.get("to")) for rel in relationships}
    for entity in entities:
        if str(entity.get("id")) not in connected:
            warnings.append({"type": "isolated_entity", "id": entity.get("id")})

    report["warnings"].extend(warnings)
    report["schematic_checks"] = [
        {"name": "required source coverage", "pass": not any(
            e["type"] in {"missing_source_inventory", "required_source_omitted", "unknown_source_id"}
            for e in report["errors"])},
        {"name": "explicit non-duplicate relation grammar", "pass": not any(
            e["type"] in {"vague_relationship_type", "duplicate_relationship", "relationship_type_evidence_mismatch"}
            for e in report["errors"])},
        {"name": "legend equals rendered relation vocabulary", "pass": not any(
            e["type"].startswith("legend_") for e in report["errors"])},
        {"name": "mechanism compartment semantics", "pass": not any(
            e["type"] in {"transport_without_compartment", "compartment_activation"}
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
    parser.add_argument("--profile", choices=["generic", "mechanism"], default="generic")
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args(argv)
    spec = science_ir.load_json(args.spec)
    with open(args.material, encoding="utf-8-sig") as fh:
        material = fh.read()
    report = audit(spec, material, args.strict_numbers, args.profile)
    science_ir.write_report(report, args.outdir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
