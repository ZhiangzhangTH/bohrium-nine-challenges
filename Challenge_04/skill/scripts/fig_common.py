"""fig_common.py — shared utilities for the Bohrium figure/PPT skills.

Centralises: relationship visual grammar, entity kind styling, deterministic
layered layout, provenance helpers, and mechanical output checks (PNG DPI,
SVG editable-text count, pptx text extraction). Every challenge skill imports
from here instead of duplicating logic.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# --------------------------------------------------------------------------- #
# Relationship visual grammar (deterministic)
# --------------------------------------------------------------------------- #
REL_STYLE = {
    "activates":      {"color": "#2e7d32", "ls": "-",  "end": "arrow"},
    "promotes":       {"color": "#2e7d32", "ls": "-",  "end": "arrow"},
    "increases":      {"color": "#2e7d32", "ls": "-",  "end": "arrow"},
    "upregulates":    {"color": "#2e7d32", "ls": "-",  "end": "arrow"},
    "leads_to":       {"color": "#37474f", "ls": "-",  "end": "arrow"},
    "flows_to":       {"color": "#37474f", "ls": "-",  "end": "arrow"},
    "produces":       {"color": "#37474f", "ls": "-",  "end": "arrow"},
    "converts_to":    {"color": "#37474f", "ls": "-",  "end": "arrow"},
    "inhibits":       {"color": "#c62828", "ls": "-",  "end": "bar"},
    "suppresses":     {"color": "#c62828", "ls": "-",  "end": "bar"},
    "decreases":      {"color": "#c62828", "ls": "-",  "end": "bar"},
    "downregulates":  {"color": "#c62828", "ls": "-",  "end": "bar"},
    "blocks":         {"color": "#c62828", "ls": "-",  "end": "bar"},
    "binds":          {"color": "#455a64", "ls": "-",  "end": "none"},
    "interacts":      {"color": "#455a64", "ls": "-",  "end": "none"},
    "associates":     {"color": "#455a64", "ls": "-",  "end": "none"},
    "modifies":       {"color": "#6a1b9a", "ls": "--", "end": "arrow"},
    "phosphorylates": {"color": "#6a1b9a", "ls": "--", "end": "arrow"},
    "regulates":      {"color": "#6a1b9a", "ls": "--", "end": "arrow"},
    "transports":     {"color": "#00695c", "ls": ":",  "end": "arrow"},
    "translocates":   {"color": "#00695c", "ls": ":",  "end": "arrow"},
}
DEFAULT_REL_STYLE = {"color": "#444444", "ls": "-", "end": "arrow"}

KIND_COLOR = {
    "gene": "#e3f2fd", "protein": "#e8f5e9", "complex": "#fff3e0",
    "cell": "#f3e5f5", "compartment": "#eceff1", "component": "#e0f7fa",
    "sample": "#fce4ec", "step": "#f5f5f5", "milestone": "#fff9c4",
    "default": "#ffffff",
}
KIND_EDGE = {
    "gene": "#1565c0", "protein": "#2e7d32", "complex": "#e65100",
    "cell": "#6a1b9a", "compartment": "#37474f", "component": "#006064",
    "sample": "#ad1457", "step": "#616161", "milestone": "#f9a825",
    "default": "#333333",
}


def rel_style(t):
    return REL_STYLE.get(t, DEFAULT_REL_STYLE)


def configure_matplotlib():
    # Editable <text> in SVG.
    matplotlib.rcParams["svg.fonttype"] = "none"
    # matplotlib 3.x does NOT do per-glyph fallback: it uses the FIRST
    # available font for every glyph. Put CJK fonts first so Chinese labels
    # render, keep DejaVu Sans last as the Latin fallback.
    _cjk_fonts = [
        "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Noto Sans SC",
        "Source Han Sans SC", "Arial Unicode MS", "DejaVu Sans", "sans-serif"]
    matplotlib.rcParams["font.family"] = "sans-serif"
    matplotlib.rcParams["font.sans-serif"] = _cjk_fonts
    matplotlib.rcParams["axes.unicode_minus"] = False


# --------------------------------------------------------------------------- #
# Spec validation
# --------------------------------------------------------------------------- #
def resolve_entities(spec):
    ents = spec.get("entities", [])
    if not ents:
        raise ValueError("spec.entities is empty; nothing to draw")
    idmap = {}
    for e in ents:
        eid = e.get("id")
        if not eid:
            raise ValueError("entity without 'id' field")
        if eid in idmap:
            raise ValueError(f"duplicate entity id: {eid}")
        idmap[eid] = e
    return ents, idmap


def validate_relationships(spec, idmap):
    rels = spec.get("relationships", [])
    for r in rels:
        for endpoint in ("from", "to"):
            eid = r.get(endpoint)
            if eid not in idmap:
                raise ValueError(f"relationship references unknown entity id: {eid!r}")
    return rels


# --------------------------------------------------------------------------- #
# Deterministic layered layout
# --------------------------------------------------------------------------- #
def topo_layers(ents, rels):
    ids = [e["id"] for e in ents]
    indeg = {i: 0 for i in ids}
    adj = {i: [] for i in ids}
    for r in rels:
        a, b = r["from"], r["to"]
        if a == b:
            continue
        adj[a].append(b)
        indeg[b] += 1
    queue = sorted([i for i in ids if indeg[i] == 0])
    order = []
    while queue:
        a = queue.pop(0)
        order.append(a)
        for b in adj[a]:
            indeg[b] -= 1
            if indeg[b] == 0:
                queue.append(b)
                queue.sort()
    if len(order) != len(ids):  # cycle
        return {i: 0 for i in ids}, True
    layer = {i: 0 for i in ids}
    for a in order:
        for b in adj[a]:
            layer[b] = max(layer[b], layer[a] + 1)
    return layer, False


def positions(ents, rels, canvas_w, canvas_h):
    """Deterministic layout. Layered (left->right) for DAGs; networkx
    spring layout with a fixed seed for cyclic graphs (feedback loops)."""
    layer, has_cycle = topo_layers(ents, rels)
    margin = 0.12
    if not has_cycle:
        by_layer = {}
        for e in ents:
            by_layer.setdefault(layer[e["id"]], []).append(e)
        n_layers = max(by_layer.keys()) + 1 if by_layer else 1
        max_rows = max(len(v) for v in by_layer.values()) or 1
        x_step = (canvas_w - 2 * margin) / max(n_layers, 1)
        y_step = (canvas_h - 2 * margin) / max(max_rows, 1)
        pos = {}
        for L in range(n_layers):
            rows = by_layer.get(L, [])
            for k, e in enumerate(rows):
                x = margin + (L + 0.5) * x_step
                y0 = margin + ((max_rows - len(rows)) / 2.0) * y_step
                pos[e["id"]] = (x, y0 + (k + 0.5) * y_step)
        return pos

    # cycle: deterministic spring layout (fixed seed -> reproducible)
    import networkx as nx
    g = nx.DiGraph()
    g.add_nodes_from([e["id"] for e in ents])
    g.add_edges_from([(r["from"], r["to"]) for r in rels])
    raw = nx.spring_layout(g, seed=42, k=1.8, iterations=120)
    xs = [p[0] for p in raw.values()]
    ys = [p[1] for p in raw.values()]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    spanx = max(maxx - minx, 1e-6)
    spany = max(maxy - miny, 1e-6)
    inner_w = canvas_w - 2 * margin
    inner_h = canvas_h - 2 * margin
    pos = {}
    for nid, (x, y) in raw.items():
        pos[nid] = (margin + (x - minx) / spanx * inner_w,
                    margin + (y - miny) / spany * inner_h)
    return pos


def draw_edge(ax, x0, y0, x1, y1, style, trim_start=0.34, trim_end=0.34):
    dx, dy = x1 - x0, y1 - y0
    dist = (dx * dx + dy * dy) ** 0.5
    if dist < 1e-9:
        return
    ux, uy = dx / dist, dy / dist
    # V4 callers pass ray/rectangle trims measured from the actual node boxes.
    trim_start = min(trim_start, dist / 2)
    trim_end = min(trim_end, dist / 2)
    sx, sy = x0 + ux * trim_start, y0 + uy * trim_start
    ex, ey = x1 - ux * trim_end, y1 - uy * trim_end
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
                color=style["color"], linewidth=2.6, solid_capstyle="round", zorder=3)


def draw_nodes(ax, ents, pos):
    for e in ents:
        x, y = pos[e["id"]]
        label = e.get("label", e.get("id", ""))
        w = min(1.9, 0.55 + 0.11 * len(label))
        h = 0.42
        kind = e.get("kind", "default")
        fc = KIND_COLOR.get(kind, KIND_COLOR["default"])
        ec = KIND_EDGE.get(kind, KIND_EDGE["default"])
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                     boxstyle="round,pad=0.02,rounding_size=0.04",
                     facecolor=fc, edgecolor=ec, linewidth=1.4, zorder=4))
        ax.text(x, y, label, ha="center", va="center", fontsize=9, zorder=5,
                color="#111111")


def draw_legend(ax, rels, spec, canvas_w):
    used = []
    for r in rels:
        t = r.get("type", "")
        if t not in used:
            used.append(t)
    if not used:
        return
    legend = spec.get("legend", {})
    ly = 0.12
    lx_step = canvas_w / (len(used) + 1)
    for k, t in enumerate(used):
        st = rel_style(t)
        lx = lx_step * (k + 1)
        ax.plot([lx - 0.18, lx + 0.18], [ly, ly], color=st["color"],
                linestyle=st["ls"], linewidth=1.8, zorder=6)
        if st["end"] == "arrow":
            ax.plot([lx + 0.18], [ly], marker=">", markersize=6, color=st["color"], zorder=6)
        elif st["end"] == "bar":
            ax.plot([lx + 0.18], [ly], marker="_", markersize=14, color=st["color"], zorder=6)
        ax.text(lx + 0.26, ly, legend.get(t, t), va="center", ha="left", fontsize=8, zorder=6)


# --------------------------------------------------------------------------- #
# Provenance + spec hashing
# --------------------------------------------------------------------------- #
def spec_sha256(spec):
    return hashlib.sha256(
        json.dumps(spec, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def build_provenance(spec, extra=None):
    ents = spec.get("entities", [])
    rels = spec.get("relationships", [])
    prov = {
        "case_id": spec.get("case_id"),
        "title": spec.get("title", ""),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "spec_sha256": spec_sha256(spec),
        "entities": [{"id": e.get("id"), "label": e.get("label", e.get("id")),
                      "source": e.get("source", "UNSPECIFIED")} for e in ents],
        "relationships": [{"from": r.get("from"), "to": r.get("to"),
                           "type": r.get("type", ""),
                           "source": r.get("source", "UNSPECIFIED")} for r in rels],
    }
    if extra:
        prov.update(extra)
    return prov


# --------------------------------------------------------------------------- #
# Mechanical output checks
# --------------------------------------------------------------------------- #
def png_info(path):
    try:
        with open(path, "rb") as fh:
            if fh.read(8) != b"\x89PNG\r\n\x1a\n":
                return None
            width = height = ppu_x = None
            unit = None
            while True:
                hdr = fh.read(8)
                if len(hdr) < 8:
                    break
                (length,) = struct.unpack(">I", hdr[:4])
                ctype = hdr[4:8].decode("latin1")
                data = fh.read(length)
                fh.read(4)
                if ctype == "IHDR":
                    width, height = struct.unpack(">II", data[:8])
                elif ctype == "pHYs":
                    ppu_x, _, unit = struct.unpack(">IIB", data[:9])
                elif ctype == "IEND":
                    break
            dpi = round(ppu_x * 0.0254) if (unit == 1 and ppu_x) else None
            return (width, height, dpi)
    except Exception:
        return None


def png_integrity(path):
    """Structural check: PNG signature, chunk lengths inside the file, IEND.

    Catches truncated/partial PNGs that still expose a readable IHDR/pHYs
    (a truncation in IDAT would otherwise pass a DPI-only check).
    """
    try:
        with open(path, "rb") as fh:
            data = fh.read()
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            return {"ok": False, "reason": "bad PNG signature", "bytes": len(data)}
        i, nchunks, seen_iend = 8, 0, False
        while i + 8 <= len(data):
            length = struct.unpack(">I", data[i:i + 4])[0]
            ctype = data[i + 4:i + 8]
            end = i + 12 + length
            if end > len(data):
                return {"ok": False,
                        "reason": f"truncated inside chunk {ctype.decode('latin1', 'replace')}",
                        "bytes": len(data)}
            nchunks += 1
            if ctype == b"IEND":
                seen_iend = True
                break
            i = end
        if not seen_iend:
            return {"ok": False, "reason": "IEND chunk missing (truncated)",
                    "bytes": len(data)}
        return {"ok": True, "reason": "complete", "bytes": len(data),
                "n_chunks": nchunks}
    except Exception as e:  # noqa: BLE001 - report, never crash the validator
        return {"ok": False, "reason": f"unreadable: {e}", "bytes": 0}


def pdf_integrity(path):
    """Structural check: %PDF header and trailing %%EOF."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
        if not data.lstrip().startswith(b"%PDF"):
            return {"ok": False, "reason": "missing %PDF header", "bytes": len(data)}
        if b"%%EOF" not in data[-2048:]:
            return {"ok": False, "reason": "missing %%EOF (truncated)", "bytes": len(data)}
        return {"ok": True, "reason": "complete", "bytes": len(data)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "reason": f"unreadable: {e}", "bytes": 0}


def svg_text_count(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return len(re.findall(r"<text\b", fh.read()))
    except Exception:
        return -1


def pptx_texts(path):
    """Return a list of text strings from a .pptx (python-pptx)."""
    from pptx import Presentation
    texts = []
    prs = Presentation(path)
    for i, slide in enumerate(prs.slides):
        for shape in slide.shapes:
            if shape.has_text_frame:
                t = "\n".join(p.text for p in shape.text_frame.paragraphs).strip()
                if t:
                    texts.append(f"[slide {i + 1}] {t}")
    return texts
