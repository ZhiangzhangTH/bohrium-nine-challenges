#!/usr/bin/env python3
"""render_mechanism.py <spec.json> <outdir>

Rendering guard around scripts/render_schematic.py (shared renderer kept
byte-identical; nothing is patched on disk).

Two layout defects of the shared renderer are corrected at call time:

1. Cyclic graphs use a spring layout mapped to the full canvas minus a fixed
   0.12-inch margin.  Node boxes are fixed-size (up to 1.9 x 0.42 in), so the
   outermost boxes are clipped by the canvas edge.  Cyclic positions are
   rescaled into a label-aware padded area.
2. Edges are trimmed by a constant 0.34 inch, which is smaller than half the
   width of a wide node box; the arrow head / inhibition bar is then drawn
   underneath the box and disappears.  Edges are trimmed to the actual box
   border here, so arrow heads (activates/phosphorylates/transports) and bar
   ends (inhibits) stay visible.

DAG positions and all other drawing code are delegated unchanged.
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "scripts"))

import fig_common as fc          # noqa: E402
import render_schematic as rs    # noqa: E402

_ORIG_POSITIONS = fc.positions
_ORIG_DRAW_EDGE = fc.draw_edge

BOX_H = 0.42
_HALF_AT = {}   # (round(x, 9), round(y, 9)) -> (half_width, half_height)


def _box_half_width(entity):
    label = entity.get("label", entity.get("id", ""))
    return min(1.9, 0.55 + 0.11 * len(label)) / 2.0


def padded_positions(ents, rels, canvas_w, canvas_h):
    pos = _ORIG_POSITIONS(ents, rels, canvas_w, canvas_h)
    _layer, has_cycle = fc.topo_layers(ents, rels)
    if has_cycle:
        pad_x = max(_box_half_width(e) for e in ents) + 0.06
        pad_y = 0.45  # half box height (0.21) + title/legend headroom
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        minx, maxx = min(xs), max(xs)
        miny, maxy = min(ys), max(ys)
        spanx = max(maxx - minx, 1e-6)
        spany = max(maxy - miny, 1e-6)
        inner_w = max(canvas_w - 2 * pad_x, 1e-6)
        inner_h = max(canvas_h - 2 * pad_y, 1e-6)
        pos = {k: (pad_x + (x - minx) / spanx * inner_w,
                   pad_y + (y - miny) / spany * inner_h)
               for k, (x, y) in pos.items()}
    _HALF_AT.clear()
    for e in ents:
        x, y = pos[e["id"]]
        _HALF_AT[(round(x, 9), round(y, 9))] = (_box_half_width(e), BOX_H / 2.0)
    return pos


def _extent(x, y, ux, uy):
    hw, hh = _HALF_AT.get((round(x, 9), round(y, 9)), (0.0, 0.0))
    tx = hw / abs(ux) if abs(ux) > 1e-9 else float("inf")
    ty = hh / abs(uy) if abs(uy) > 1e-9 else float("inf")
    return min(tx, ty)


def draw_edge_to_border(ax, x0, y0, x1, y1, style):
    dx, dy = x1 - x0, y1 - y0
    dist = (dx * dx + dy * dy) ** 0.5
    if dist < 1e-9:
        return
    ux, uy = dx / dist, dy / dist
    t0 = _extent(x0, y0, ux, uy) + 0.03
    t1 = _extent(x1, y1, ux, uy) + 0.03
    if t0 + t1 >= dist:
        return
    sx, sy = x0 + ux * t0, y0 + uy * t0
    ex, ey = x1 - ux * t1, y1 - uy * t1
    ax.plot([sx, ex], [sy, ey], color=style["color"], linestyle=style["ls"],
            linewidth=1.8, solid_joinstyle="round", zorder=2)
    head = 0.10
    if style["end"] == "arrow":
        bx, by = ex - ux * head, ey - uy * head
        px, py = -uy, ux
        w = head * 0.55
        ax.plot([ex, bx + px * w, bx - px * w, ex],
                [ey, by + py * w, by - py * w, ey],
                color=style["color"], linewidth=1.4, zorder=3)
    elif style["end"] == "bar":
        px, py = -uy, ux
        h = head * 0.9
        ax.plot([ex + px * h, ex - px * h], [ey + py * h, ey - py * h],
                color=style["color"], linewidth=2.6, solid_capstyle="round", zorder=5)


def main(argv):
    if len(argv) < 2:
        print("usage: render_mechanism.py <spec.json> <outdir>", file=sys.stderr)
        return 2
    spec_path, outdir = argv[0], argv[1]
    try:
        with open(spec_path, encoding="utf-8-sig") as fh:
            spec = json.load(fh)
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[render_mechanism] ERROR: invalid input: {e}", file=sys.stderr)
        return 2
    fc.positions = padded_positions
    fc.draw_edge = draw_edge_to_border
    try:
        out = rs.render(spec, outdir)
    except ValueError as e:
        print(f"[render_mechanism] ERROR: {e}", file=sys.stderr)
        return 2
    _layer, has_cycle = fc.topo_layers(spec.get("entities", []),
                                       spec.get("relationships", []))
    prov_path = os.path.join(outdir, "provenance.json")
    if os.path.isfile(prov_path):
        with open(prov_path, encoding="utf-8") as fh:
            prov = json.load(fh)
        prov["renderer"] = "render_schematic.py"
        prov["render_wrapper"] = "render_mechanism.py"
        prov["layout"] = "spring-cyclic-padded" if has_cycle else "layered-dag"
        prov["edge_trim"] = "box-border-aware"
        with open(prov_path, "w", encoding="utf-8") as fh:
            json.dump(prov, fh, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
