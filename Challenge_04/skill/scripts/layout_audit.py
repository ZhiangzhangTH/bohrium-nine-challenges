#!/usr/bin/env python3
"""Deterministic node-box layout audit and repair for CH04 schematics."""

from __future__ import annotations

import json
import os

import fig_common as fc

GAP = 0.10
X_MARGIN = 0.15
Y_MARGIN = 0.58  # reserve title and legend bands


def box(entity):
    label = entity.get("label", entity.get("id", ""))
    return min(1.9, 0.55 + 0.11 * len(label)), 0.42


def rectangles(entities, positions):
    result = {}
    for entity in entities:
        width, height = box(entity)
        x, y = positions[entity["id"]]
        result[entity["id"]] = [x - width / 2, y - height / 2,
                                x + width / 2, y + height / 2]
    return result


def audit_positions(entities, positions, canvas_w, canvas_h):
    rects = rectangles(entities, positions)
    boundary = []
    for entity in entities:
        eid = entity["id"]
        left, bottom, right, top = rects[eid]
        if (left < X_MARGIN - 1e-9 or right > canvas_w - X_MARGIN + 1e-9 or
                bottom < Y_MARGIN - 1e-9 or top > canvas_h - Y_MARGIN + 1e-9):
            boundary.append(eid)
    overlaps = []
    ids = [entity["id"] for entity in entities]
    for i, left_id in enumerate(ids):
        a = rects[left_id]
        for right_id in ids[i + 1:]:
            b = rects[right_id]
            overlap_x = min(a[2], b[2]) - max(a[0], b[0])
            overlap_y = min(a[3], b[3]) - max(a[1], b[1])
            if overlap_x > -GAP and overlap_y > -GAP:
                overlaps.append({"a": left_id, "b": right_id,
                                 "overlap_x": overlap_x, "overlap_y": overlap_y})
    return {"all_pass": not boundary and not overlaps,
            "boundary_violations": boundary, "overlaps": overlaps,
            "rectangles": rects,
            "safe_area": [X_MARGIN, Y_MARGIN, canvas_w - X_MARGIN, canvas_h - Y_MARGIN]}


def repair_positions(entities, relationships, canvas_w, canvas_h):
    positions = dict(fc.positions(entities, relationships, canvas_w, canvas_h))
    initial = dict(positions)
    for entity in entities:
        width, height = box(entity)
        x, y = positions[entity["id"]]
        positions[entity["id"]] = (
            min(max(x, X_MARGIN + width / 2), canvas_w - X_MARGIN - width / 2),
            min(max(y, Y_MARGIN + height / 2), canvas_h - Y_MARGIN - height / 2))
    iterations = 0
    for iterations in range(1, 301):
        report = audit_positions(entities, positions, canvas_w, canvas_h)
        if not report["overlaps"]:
            break
        for overlap in report["overlaps"]:
            aid, bid = overlap["a"], overlap["b"]
            ax, ay = positions[aid]
            bx, by = positions[bid]
            dx, dy = bx - ax, by - ay
            a_rect, b_rect = report["rectangles"][aid], report["rectangles"][bid]
            move_x = min(a_rect[2], b_rect[2]) - max(a_rect[0], b_rect[0]) + GAP
            move_y = min(a_rect[3], b_rect[3]) - max(a_rect[1], b_rect[1]) + GAP
            if move_x <= move_y:
                direction = 1 if dx >= 0 else -1
                ax -= direction * move_x / 2
                bx += direction * move_x / 2
            else:
                direction = 1 if dy >= 0 else -1
                ay -= direction * move_y / 2
                by += direction * move_y / 2
            positions[aid] = (ax, ay)
            positions[bid] = (bx, by)
        for entity in entities:
            width, height = box(entity)
            x, y = positions[entity["id"]]
            positions[entity["id"]] = (
                min(max(x, X_MARGIN + width / 2), canvas_w - X_MARGIN - width / 2),
                min(max(y, Y_MARGIN + height / 2), canvas_h - Y_MARGIN - height / 2))
    report = audit_positions(entities, positions, canvas_w, canvas_h)
    report.update({"iterations": iterations,
                   "repaired": any(positions[e["id"]] != initial[e["id"]] for e in entities),
                   "initial_audit": audit_positions(entities, initial, canvas_w, canvas_h),
                   "method": "deterministic pairwise box separation with fixed bounds"})
    return positions, report


def edge_trims(source_entity, target_entity, source_xy, target_xy, clearance=0.06):
    """Distance from each node centre to its own box edge along the connector.

    A fixed trim hides arrowheads behind wide boxes; this computes the actual
    ray/rectangle intersection plus a small visible clearance.
    """
    dx, dy = target_xy[0] - source_xy[0], target_xy[1] - source_xy[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length < 1e-9:
        return 0.0, 0.0
    ux, uy = abs(dx / length), abs(dy / length)

    def distance(entity):
        width, height = box(entity)
        tx = (width / 2 + clearance) / ux if ux > 1e-9 else float("inf")
        ty = (height / 2 + clearance) / uy if uy > 1e-9 else float("inf")
        return min(tx, ty)

    return distance(source_entity), distance(target_entity)


def write_report(report, outdir):
    path = os.path.join(outdir, "layout_audit.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return path
