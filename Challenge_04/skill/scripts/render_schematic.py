#!/usr/bin/env python3
"""render_schematic.py <spec.json> <outdir>

Deterministic editable-vector schematic renderer (mechanism / pathway /
apparatus / technical-route / flow). Used by Challenges 01, 03, 04.

Outputs figure.svg (editable <text>), figure.png (spec DPI), figure.pdf,
provenance.json.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib.pyplot as plt

import fig_common as fc
import layout_audit


def render(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    fc.configure_matplotlib()
    ents, idmap = fc.resolve_entities(spec)
    rels = fc.validate_relationships(spec, idmap)

    exp = spec.get("export", {})
    cw = float(exp.get("width_in", 7.0))
    ch = float(exp.get("height_in", 4.5))
    dpi = int(exp.get("dpi", 300))

    pos, layout_report = layout_audit.repair_positions(ents, rels, cw, ch)
    fig, ax = plt.subplots(figsize=(cw, ch), dpi=dpi)
    ax.set_xlim(0, cw); ax.set_ylim(0, ch)
    ax.axis("off"); ax.set_aspect("equal")

    entity_by_id = {entity["id"]: entity for entity in ents}
    for r in rels:
        trim_start, trim_end = layout_audit.edge_trims(
            entity_by_id[r["from"]], entity_by_id[r["to"]],
            pos[r["from"]], pos[r["to"]])
        fc.draw_edge(ax, *pos[r["from"]], *pos[r["to"]], fc.rel_style(r.get("type", "")),
                     trim_start=trim_start, trim_end=trim_end)
    fc.draw_nodes(ax, ents, pos)

    title = spec.get("title", "")
    if title:
        ax.text(cw / 2, ch - 0.18, title, ha="center", va="center",
                fontsize=11, fontweight="bold", zorder=6)
    fc.draw_legend(ax, rels, spec, cw)

    fig.tight_layout(pad=0.4)
    svg = os.path.join(outdir, "figure.svg")
    png = os.path.join(outdir, "figure.png")
    pdf = os.path.join(outdir, "figure.pdf")
    fig.savefig(svg, format="svg")
    fig.savefig(png, format="png", dpi=dpi)
    fig.savefig(pdf, format="pdf")
    plt.close(fig)

    prov = fc.build_provenance(spec, extra={"renderer": "render_schematic.py"})
    with open(os.path.join(outdir, "provenance.json"), "w", encoding="utf-8") as fh:
        json.dump(prov, fh, ensure_ascii=False, indent=2)
    layout_report["case_id"] = spec.get("case_id")
    layout_audit.write_report(layout_report, outdir)

    return {"svg": svg, "png": png, "pdf": pdf, "layout_audit": "layout_audit.json",
            "n_entities": len(ents), "n_relationships": len(rels),
            "layout_all_pass": layout_report["all_pass"]}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("outdir")
    a = ap.parse_args(argv)
    with open(a.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    try:
        out = render(spec, a.outdir)
    except ValueError as e:
        print(f"[render_schematic] ERROR: {e}", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
