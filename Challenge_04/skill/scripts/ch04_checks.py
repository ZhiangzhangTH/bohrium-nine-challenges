#!/usr/bin/env python3
"""CH04-specific source coverage, interface, direction and numbering audits.

The shared science_ir checker remains untouched.  This module adds only checks
whose semantics are explicit in spec.json; it does not infer missing apparatus
connections from domain knowledge.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

from science_ir import audit_spec, load_json, norm_text, source_quote, write_report

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"
RECYCLE_CUES = ("回流", "返回", "回到", "循环", "反馈", "recycle", "return", "feedback")
PORT_DIRECTIONS = {"in", "out", "bidirectional"}
PORT_SIDES = {"north", "south", "east", "west"}
MEDIA = {"material", "energy", "information", "unspecified"}


def step_number(label):
    text = str(label or "").strip()
    if text.startswith(tuple(CIRCLED)):
        return CIRCLED.index(text[0]) + 1
    match = re.match(r"^步骤\s*([①②③④⑤⑥⑦⑧⑨⑩])", text)
    if match:
        return CIRCLED.index(match.group(1)) + 1
    match = re.match(r"^步骤\s*(\d+)", text)
    if match:
        return int(match.group(1))
    match = re.match(r"^[（(]?(\d+)[）)]?\s*[.、．]", text)
    return int(match.group(1)) if match else None


def _evidence(item, key="direction_evidence"):
    value = item.get(key) or item.get("source") or ""
    if isinstance(value, dict):
        value = value.get("quote") or value.get("text") or ""
    return str(value).strip()


def _has_path(rels, start, goal, skip=None):
    if start == goal:
        return True
    adjacency = {}
    for index, rel in enumerate(rels):
        if index == skip:
            continue
        adjacency.setdefault(rel.get("from"), []).append(rel.get("to"))
    stack, seen = [start], set()
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        for nxt in adjacency.get(node, []):
            if nxt == goal:
                return True
            stack.append(nxt)
    return False


def audit(spec, material_text, strict_numbers=False):
    report = audit_spec(spec, material_text, strict_numbers)
    errors, warnings = report["errors"], report["warnings"]
    material = str(material_text or "")
    material_norm = norm_text(material)

    def error(kind, **detail):
        errors.append({"type": kind, **detail})

    if not material.strip() and not any(e.get("type") == "empty_material" for e in errors):
        error("empty_material", detail="source material is empty; no source can be verified")

    entities = spec.get("entities", []) or []
    rels = spec.get("relationships", []) or []
    if not isinstance(entities, list) or not entities:
        error("empty_entities", detail="at least one source-bound entity is required")
        entities = []
    if not isinstance(rels, list):
        error("invalid_relationships", detail="relationships must be a list")
        rels = []

    if "n_entities" in spec and spec.get("n_entities") != len(entities):
        error("declared_count_mismatch", field="n_entities", declared=spec.get("n_entities"), actual=len(entities))
    if "n_relationships" in spec and spec.get("n_relationships") != len(rels):
        error("declared_count_mismatch", field="n_relationships", declared=spec.get("n_relationships"), actual=len(rels))

    # Coverage is an explicit inventory built while reading the material.  It is
    # intentionally mandatory for complete V4 deliveries: anchoring only the
    # items that happened to be drawn cannot reveal omissions.
    inventory = spec.get("source_inventory", []) or []
    inventory_ids = set()
    if not isinstance(inventory, list) or not inventory:
        error("missing_source_inventory", detail="required material items and used_source_ids must be declared")
        inventory = []
    for index, item in enumerate(inventory):
        if not isinstance(item, dict):
            error("invalid_source_inventory", index=index)
            continue
        iid = str(item.get("id") or item.get("label") or f"inventory[{index}]")
        inventory_ids.add(iid)
        quote = source_quote(item)
        if not quote:
            error("missing_inventory_source", id=iid)
        elif not material.strip() or norm_text(quote) not in material_norm:
            error("inventory_source_not_found", id=iid, quote=quote[:240])
    used_ids = {str(x) for x in spec.get("used_source_ids", []) or []}
    for unknown in sorted(used_ids - inventory_ids):
        error("unknown_used_source_id", id=unknown)

    idmap = {str(e.get("id")): e for e in entities if isinstance(e, dict) and e.get("id")}
    for eid, entity in idmap.items():
        if entity.get("kind") not in {"component", "step", "milestone"}:
            error("invalid_entity_kind", id=eid, kind=entity.get("kind"))

    # Explicit ports are physical claims and therefore need their own anchors.
    # With no declared ports the renderer uses drawing anchors only and does not
    # claim that a physical inlet/outlet is known.
    ports_by_entity = {}
    for eid, entity in idmap.items():
        ports = entity.get("ports", []) or []
        pmap = {}
        if not isinstance(ports, list):
            error("invalid_ports", entity=eid)
            continue
        for index, port in enumerate(ports):
            if not isinstance(port, dict) or not port.get("id"):
                error("invalid_port", entity=eid, index=index)
                continue
            pid = str(port["id"])
            if pid in pmap:
                error("duplicate_port", entity=eid, port=pid)
            pmap[pid] = port
            if port.get("direction") not in PORT_DIRECTIONS:
                error("invalid_port_direction", entity=eid, port=pid, direction=port.get("direction"))
            if port.get("side", "east" if port.get("direction") == "out" else "west") not in PORT_SIDES:
                error("invalid_port_side", entity=eid, port=pid, side=port.get("side"))
            quote = source_quote(port) or source_quote(entity)
            if not quote or not material.strip() or norm_text(quote) not in material_norm:
                error("port_source_not_found", entity=eid, port=pid, quote=quote[:240])
        ports_by_entity[eid] = pmap

    seen_relationships = set()
    explicit_pairs = 0
    for index, rel in enumerate(rels):
        if not isinstance(rel, dict):
            continue
        signature = (rel.get("from"), rel.get("to"), rel.get("type"), rel.get("from_port"), rel.get("to_port"))
        if signature in seen_relationships:
            error("duplicate_relationship", index=index)
        seen_relationships.add(signature)
        if rel.get("type") not in {"flows_to", "leads_to", "next_step"}:
            error("invalid_relationship_type", index=index, relationship_type=rel.get("type"))
        if rel.get("medium", "unspecified") not in MEDIA:
            error("invalid_flow_medium", index=index, medium=rel.get("medium"))
        evidence = _evidence(rel)
        if not evidence or not material.strip() or norm_text(evidence) not in material_norm:
            error("direction_evidence_not_found", index=index, quote=evidence[:240])

        from_port, to_port = rel.get("from_port"), rel.get("to_port")
        if from_port is not None or to_port is not None:
            explicit_pairs += 1
            if from_port is None or to_port is None:
                error("incomplete_interface_pair", index=index)
            else:
                source = ports_by_entity.get(str(rel.get("from")), {}).get(str(from_port))
                target = ports_by_entity.get(str(rel.get("to")), {}).get(str(to_port))
                if source is None:
                    error("unknown_from_port", index=index, port=str(from_port))
                elif source.get("direction") == "in":
                    error("from_port_direction_conflict", index=index, port=str(from_port))
                if target is None:
                    error("unknown_to_port", index=index, port=str(to_port))
                elif target.get("direction") == "out":
                    error("to_port_direction_conflict", index=index, port=str(to_port))
        else:
            warnings.append({"type": "drawing_anchors_only", "index": index,
                             "detail": "no physical port pair declared; no interface fact inferred"})

        role = rel.get("role")
        if role not in {None, "main", "recycle", "branch"}:
            error("invalid_relationship_role", index=index, role=role)
        evidence_lower = evidence.lower()
        # Every edge on a directed cycle is a "cycle-closing edge" by _has_path,
        # so cycle membership alone must not condemn ordinary main-flow edges.
        # Consistency is judged between declared role, textual recycle evidence,
        # and whether the declared recycle edge actually closes a loop.
        is_cycle_edge = _has_path(rels, rel.get("to"), rel.get("from"), skip=index)
        has_recycle_cue = any(cue in evidence_lower for cue in RECYCLE_CUES)
        if role == "recycle":
            if not has_recycle_cue:
                error("recycle_evidence_missing", index=index)
            if not is_cycle_edge:
                error("recycle_conflict", index=index, detail="declared recycle edge is not part of a cycle")
        elif role == "main" and has_recycle_cue and is_cycle_edge:
            error("recycle_conflict", index=index,
                  detail="declared main flow but its own evidence describes recycle/return")
        elif has_recycle_cue and not is_cycle_edge and role is None:
            error("unexplained_cycle", index=index,
                  detail="recycle/return evidence present but the graph has no matching cycle")
        elif has_recycle_cue and is_cycle_edge and role is None:
            warnings.append({"type": "recycle_role_undeclared", "index": index,
                             "detail": "recycle evidence found; set role=recycle explicitly"})

    # Numbered steps retain the source label and source order.  Parallel/custom
    # routes can opt out of the chain check explicitly, never by silent guessing.
    steps = [e for e in entities if isinstance(e, dict) and e.get("kind") == "step"]
    numbered = [(e, step_number(e.get("label"))) for e in steps]
    numbered = [(e, n) for e, n in numbered if n is not None]
    if numbered:
        nums = [n for _, n in numbered]
        if nums != list(range(1, len(numbered) + 1)):
            error("step_numbering", detail=f"expected 1..N in entity order, got {nums}")
        positions = [material_norm.find(norm_text(e.get("label"))) for e, _ in numbered]
        if any(p < 0 for p in positions) or any(positions[i] >= positions[i + 1] for i in range(len(positions) - 1)):
            error("step_source_order", positions=positions)
        if spec.get("step_policy", "sequential") == "sequential" and len(numbered) > 1:
            step_ids = [str(e["id"]) for e, _ in numbered]
            expected = list(zip(step_ids, step_ids[1:]))
            actual = [(str(r.get("from")), str(r.get("to"))) for r in rels
                      if isinstance(r, dict) and r.get("type") in {"leads_to", "next_step"}
                      and str(r.get("from")) in step_ids and str(r.get("to")) in step_ids]
            if actual != expected:
                error("step_chain", expected=expected, actual=actual)

    coverage = report.get("coverage", {})
    coverage_pass = bool(coverage.get("available")) and not coverage.get("missing") and not any(
        e.get("type", "").startswith(("missing_source_inventory", "invalid_source_inventory",
                                      "missing_inventory_source", "inventory_source_not_found",
                                      "unknown_used_source_id")) for e in errors)
    interface_types = {"incomplete_interface_pair", "unknown_from_port", "unknown_to_port",
                       "from_port_direction_conflict", "to_port_direction_conflict", "invalid_port",
                       "duplicate_port", "invalid_port_direction", "invalid_port_side", "port_source_not_found"}
    direction_types = {"direction_evidence_not_found", "recycle_evidence_missing", "recycle_conflict",
                       "unexplained_cycle", "invalid_relationship_type", "invalid_flow_medium"}
    step_types = {"step_numbering", "step_source_order", "step_chain"}
    report["ch04_checks"] = [
        {"name": "source material is non-empty", "pass": bool(material.strip()), "measured": len(material)},
        {"name": "required material coverage", "pass": coverage_pass, "measured": coverage},
        {"name": "interface pairs and port directions", "pass": not any(e.get("type") in interface_types for e in errors),
         "measured": f"{explicit_pairs} explicit pair(s); undeclared pairs use drawing anchors only"},
        {"name": "direction evidence and recycle consistency", "pass": not any(e.get("type") in direction_types for e in errors),
         "measured": f"{len(rels)} relationship(s)"},
        {"name": "step numbering/source order/chain", "pass": not any(e.get("type") in step_types for e in errors),
         "measured": f"{len(numbered)} numbered step(s)"},
    ]
    anchor_types = {"empty_material", "missing_source", "source_not_found", "direction_evidence_not_found",
                    "missing_inventory_source", "inventory_source_not_found", "port_source_not_found"}
    structure_types = {"empty_entities", "invalid_entity", "missing_entity_id", "duplicate_entity_id",
                       "invalid_relationship", "missing_endpoint", "unknown_entity", "declared_count_mismatch"}
    report["all_anchored"] = not any(e.get("type") in anchor_types for e in errors)
    report["structure_valid"] = not any(e.get("type") in structure_types for e in errors)
    report["n_problems"] = len(errors)
    report["ok"] = not errors
    report["note"] = "Mechanical evidence/interface/graph checks only; not scientific certification."
    return report


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("spec")
    parser.add_argument("material")
    parser.add_argument("outdir")
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args(argv)
    try:
        spec = load_json(args.spec)
        material = ""
        if os.path.isfile(args.material):
            with open(args.material, encoding="utf-8-sig") as handle:
                material = handle.read()
        report = audit(spec, material, args.strict_numbers)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[ch04_checks] invalid input: {exc}", file=sys.stderr)
        return 2
    write_report(report, args.outdir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
