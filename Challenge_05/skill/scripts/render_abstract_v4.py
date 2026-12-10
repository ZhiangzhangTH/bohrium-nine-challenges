#!/usr/bin/env python3
"""render_abstract_v4.py <spec.json> <outdir>

Deterministic single-page Graphical Abstract layout (Challenge 05).
Places a reading-ordered sequence of panels (question -> method -> result ->
conclusion) with editable text blocks and arrows, then exports SVG/PNG/PDF and
a provenance map tying each panel back to its source.

The skill deliberately does NOT use a generative image model: the abstract is
built from a structured panel spec so the same input reproduces the same layout.

V3 (merged back into Shared_Skills):
  * optional `layout.cols` (default min(n, 4), backward compatible);
  * row-wrap connectors are orthogonal elbows (no line through panels);
  * `points` beyond MAX_POINTS are truncated, and the truncation is RECORDED
    in provenance.json (`points_total` / `points_rendered` / `truncated`)
    instead of being silent;
  * bullet spacing adapts to panel height so 3-row layouts stay inside the box.
Text is still fixed-size and not auto-wrapped: very long bullet strings can
still overflow a panel horizontally (documented limit, see SKILL.md).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import fig_common as fc

MAX_POINTS = 4


def _sanitize_svg_ids(path):
    """matplotlib derives SVG clip-path ids from object memory addresses, so two
    identical renders differ by a token such as p958921f488. Renumber them in
    order of appearance to make the SVG byte-reproducible."""
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    mapping = {}
    for m in re.findall(r"p[0-9a-f]{10}", txt):
        if m not in mapping:
            mapping[m] = f"clip{len(mapping)}"

    def repl(mo):
        return mapping.get(mo.group(0), mo.group(0))

    txt = re.sub(r"p[0-9a-f]{10}", repl, txt)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(txt)


def fit_text_blocks(fig, ax, records, min_font=6.0):
    """Measure rendered text extents and shrink only overflowing blocks.

    This uses Matplotlib's real font renderer, not a character-count estimate.
    A block that still overflows at min_font is a failed layout, not a warning.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inverse = ax.transData.inverted()
    results = []
    for record in records:
        artist = record["artist"]
        initial = float(artist.get_fontsize())
        final = initial
        while True:
            fig.canvas.draw()
            bounds = artist.get_window_extent(renderer=renderer).transformed(inverse)
            x0, y0, x1, y1 = record["panel_bounds"]
            overflow = max(x0 - bounds.x0, bounds.x1 - x1,
                           y0 - bounds.y0, bounds.y1 - y1, 0.0)
            if overflow <= 1e-6:
                fits = True
                break
            if final - 0.5 < min_font:
                fits = False
                break
            final = round(final - 0.5, 2)
            artist.set_fontsize(final)
        results.append({"panel_id": record["panel_id"], "kind": record["kind"],
                        "text": artist.get_text(), "initial_font_pt": initial,
                        "final_font_pt": final, "fits": fits,
                        "overflow_in": float(overflow),
                        "text_bounds": [bounds.x0, bounds.y0, bounds.x1, bounds.y1],
                        "panel_bounds": list(record["panel_bounds"])})
    return {"all_pass": all(item["fits"] for item in results),
            "min_font_pt": min_font, "n_text_blocks": len(results),
            "n_repaired": sum(item["final_font_pt"] < item["initial_font_pt"] for item in results),
            "items": results}


def render(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    fc.configure_matplotlib()
    panels = spec.get("panels", [])
    if not panels:
        raise ValueError("spec.panels is empty; nothing to lay out")
    exp = spec.get("export", {})
    cw = float(exp.get("width_in", 8.5))
    ch = float(exp.get("height_in", 5.0))
    dpi = int(exp.get("dpi", 300))

    n = len(panels)
    # Optional per-spec column count: a single-column vertical layout is
    # possible. Default remains min(n, 4) for backward compatibility.
    layout = spec.get("layout", {})
    cols = int(layout.get("cols", min(n, 4)))
    cols = max(1, min(cols, n))
    rows = (n + cols - 1) // cols

    fig, ax = plt.subplots(figsize=(cw, ch), dpi=dpi)
    ax.set_xlim(0, cw); ax.set_ylim(0, ch)
    ax.axis("off"); ax.set_aspect("equal")
    fit_records = []

    title = spec.get("title", "")
    if title:
        ax.text(cw / 2, ch - 0.22, title, ha="center", va="center",
                fontsize=12, fontweight="bold", zorder=6)

    margin_x, margin_y = 0.35, 0.55
    top = ch - 0.55
    usable_w = cw - 2 * margin_x
    usable_h = top - margin_y
    pw = usable_w / cols
    ph = usable_h / rows

    centers = []
    truncation = []
    for i, p in enumerate(panels):
        r, c = divmod(i, cols)
        cx = margin_x + (c + 0.5) * pw
        cy = top - (r + 0.5) * ph
        centers.append((cx, cy))
        panel_bounds = (cx - pw / 2 + 0.06, cy - ph / 2 + 0.08,
                        cx + pw / 2 - 0.06, cy + ph / 2 - 0.08)
        # panel box
        ax.add_patch(FancyBboxPatch((panel_bounds[0], panel_bounds[1]),
                     pw - 0.12, ph - 0.16,
                     boxstyle="round,pad=0.02,rounding_size=0.06",
                     facecolor="#fafafa", edgecolor="#9e9e9e", linewidth=1.1, zorder=3))
        # panel header (step role + id)
        role = p.get("role", "")
        role_text = ax.text(cx, cy + ph / 2 - 0.22, f"{role}", ha="center", va="center",
                            fontsize=8.5, fontweight="bold", color="#555555", zorder=5)
        fit_records.append({"artist": role_text, "panel_bounds": panel_bounds,
                            "panel_id": p.get("id"), "kind": "role"})
        # panel title
        title_text = ax.text(cx, cy + 0.14, p.get("title", ""), ha="center", va="center",
                             fontsize=9.5, fontweight="bold", wrap=True, zorder=5)
        fit_records.append({"artist": title_text, "panel_bounds": panel_bounds,
                            "panel_id": p.get("id"), "kind": "title"})
        # bullet points (max MAX_POINTS; spacing shrinks for short panels)
        pts = p.get("points", [])
        shown = pts[:MAX_POINTS]
        if len(pts) > MAX_POINTS:
            truncation.append({"id": p.get("id"),
                               "points_total": len(pts),
                               "points_rendered": MAX_POINTS})
        avail = max(0.10, ph / 2 - 0.20)
        step = min(0.22, avail / max(1, len(shown)))
        y = cy - 0.02
        for pt in shown:
            bullet = ax.text(cx - pw / 2 + 0.18, y, "• " + pt, ha="left", va="center",
                             fontsize=7.5, wrap=True, zorder=5)
            fit_records.append({"artist": bullet, "panel_bounds": panel_bounds,
                                "panel_id": p.get("id"), "kind": "point"})
            y -= step

    # reading-order arrows between adjacent panels
    for i in range(n - 1):
        x0, y0 = centers[i]
        x1, y1 = centers[i + 1]
        if i // cols == (i + 1) // cols:
            # same row: arrow from right edge of i to left edge of i+1
            fc.draw_edge(ax, x0 + pw / 2 - 0.08, y0, x1 - pw / 2 + 0.08, y1,
                         {"color": "#37474f", "ls": "-", "end": "arrow"})
        else:
            # Row wrap: orthogonal elbow from bottom edge of i down to the
            # top edge of i+1, staying inside the inter-row gap so the
            # connector does not cross other panels.
            y_bot = y0 - ph / 2 + 0.08
            y_top_next = y1 + ph / 2 - 0.08
            y_mid = (y_bot + y_top_next) / 2.0
            ax.plot([x0, x0], [y_bot, y_mid], color="#37474f",
                    linewidth=1.8, solid_joinstyle="round", zorder=2)
            ax.plot([x0, x1], [y_mid, y_mid], color="#37474f",
                    linewidth=1.8, solid_joinstyle="round", zorder=2)
            ax.plot([x1, x1], [y_mid, y_top_next], color="#37474f",
                    linewidth=1.8, solid_joinstyle="round", zorder=2)
            head = 0.05
            ax.plot([x1, x1 - head, x1 + head],
                    [y_top_next, y_top_next + head, y_top_next + head],
                    color="#37474f", linewidth=1.4, zorder=3)

    fig.tight_layout(pad=0.3)
    text_fit = fit_text_blocks(fig, ax, fit_records,
                               min_font=float(spec.get("layout", {}).get("min_font_pt", 6.0)))
    svg = os.path.join(outdir, "figure.svg")
    png = os.path.join(outdir, "figure.png")
    pdf = os.path.join(outdir, "figure.pdf")
    # Strip embedded timestamps so the same spec yields byte-identical files
    # (reproducibility claim in SKILL.md is checkable, not just structural).
    fig.savefig(svg, format="svg", metadata={"Date": None})
    fig.savefig(png, format="png", dpi=dpi)
    fig.savefig(pdf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    _sanitize_svg_ids(svg)

    prov = {
        "case_id": spec.get("case_id"),
        "title": title,
        "generated_at": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat(),
        "renderer": "render_abstract_v4.py",
        "spec_sha256": fc.spec_sha256(spec),
        "layout": {"cols": cols, "rows": rows,
                   "width_in": cw, "height_in": ch, "dpi": dpi},
        "panels": [{"id": p.get("id"), "role": p.get("role"),
                    "title": p.get("title", ""),
                    "source": p.get("source", "UNSPECIFIED"),
                    "points_total": len(p.get("points", [])),
                    "points_rendered": min(MAX_POINTS, len(p.get("points", []))),
                    "truncated": len(p.get("points", [])) > MAX_POINTS}
                   for p in panels],
        "truncation": truncation,
        "max_points_per_panel": MAX_POINTS,
        "text_fit": {"all_pass": text_fit["all_pass"],
                     "n_text_blocks": text_fit["n_text_blocks"],
                     "n_repaired": text_fit["n_repaired"]},
    }
    with open(os.path.join(outdir, "provenance.json"), "w", encoding="utf-8") as fh:
        json.dump(prov, fh, ensure_ascii=False, indent=2)
    text_fit["case_id"] = spec.get("case_id")
    with open(os.path.join(outdir, "text_fit.json"), "w", encoding="utf-8") as fh:
        json.dump(text_fit, fh, ensure_ascii=False, indent=2)

    return {"svg": svg, "png": png, "pdf": pdf, "n_panels": n,
            "cols": cols, "rows": rows, "truncated_panels": truncation,
            "text_fit": "text_fit.json", "text_fit_all_pass": text_fit["all_pass"]}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("outdir")
    a = ap.parse_args(argv)
    with open(a.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    try:
        out = render(spec, a.outdir)
    except ValueError as e:
        print(f"[render_abstract] ERROR: {e}", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["text_fit_all_pass"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
