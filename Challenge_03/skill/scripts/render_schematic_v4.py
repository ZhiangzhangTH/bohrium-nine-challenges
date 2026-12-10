#!/usr/bin/env python3
"""V4 schematic renderer with measured node boxes and visible edge endpoints."""

from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib.pyplot as plt

import edge_geometry
import fig_common as fc
import layout_audit


def render(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    fc.configure_matplotlib()
    entities, idmap = fc.resolve_entities(spec)
    relationships = fc.validate_relationships(spec, idmap)
    export = spec.get("export", {})
    canvas_w = float(export.get("width_in", 7.0))
    canvas_h = float(export.get("height_in", 4.5))
    dpi = int(export.get("dpi", 300))
    positions, layout = layout_audit.repair_positions(entities, relationships, canvas_w, canvas_h)

    fig, ax = plt.subplots(figsize=(canvas_w, canvas_h), dpi=dpi)
    ax.set_xlim(0, canvas_w)
    ax.set_ylim(0, canvas_h)
    ax.axis("off")
    ax.set_aspect("equal")
    entity_by_id = {entity["id"]: entity for entity in entities}
    for relationship in relationships:
        start, end = layout_audit.edge_trims(
            entity_by_id[relationship["from"]], entity_by_id[relationship["to"]],
            positions[relationship["from"]], positions[relationship["to"]])
        edge_geometry.draw_edge(ax, *positions[relationship["from"]],
                                *positions[relationship["to"]],
                                fc.rel_style(relationship.get("type", "")), start, end)
    fc.draw_nodes(ax, entities, positions)
    title = spec.get("title", "")
    if title:
        ax.text(canvas_w / 2, canvas_h - 0.18, title, ha="center", va="center",
                fontsize=11, fontweight="bold", zorder=6)
    fc.draw_legend(ax, relationships, spec, canvas_w)
    fig.tight_layout(pad=0.4)
    paths = {kind: os.path.join(outdir, f"figure.{kind}") for kind in ("svg", "png", "pdf")}
    fig.savefig(paths["svg"], format="svg")
    fig.savefig(paths["png"], format="png", dpi=dpi)
    fig.savefig(paths["pdf"], format="pdf")
    plt.close(fig)

    provenance = fc.build_provenance(spec, extra={"renderer": "render_schematic_v4.py",
                                                 "layout": "box-audited",
                                                 "edge_trim": "ray-rectangle"})
    with open(os.path.join(outdir, "provenance.json"), "w", encoding="utf-8") as fh:
        json.dump(provenance, fh, ensure_ascii=False, indent=2)
    layout["case_id"] = spec.get("case_id")
    layout_audit.write_report(layout, outdir)
    return {**paths, "layout_audit": "layout_audit.json",
            "n_entities": len(entities), "n_relationships": len(relationships),
            "layout_all_pass": layout["all_pass"]}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("spec")
    parser.add_argument("outdir")
    args = parser.parse_args(argv)
    with open(args.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    result = render(spec, args.outdir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["layout_all_pass"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[render_schematic_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
