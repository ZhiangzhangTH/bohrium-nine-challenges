#!/usr/bin/env python3
"""render_chart.py <spec.json> <outdir>

Deterministic scientific data-chart renderer (Challenge 02).
Supports bar / line / scatter / heatmap with optional error bars.
Every series (and each cell for heatmaps) carries a `source` field so the
figure stays traceable to the source table. Numbers are plotted exactly as
given; no model rounding.

Outputs figure.svg (editable <text>), figure.png (spec DPI), figure.pdf,
provenance.json.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import fig_common as fc


def _render_xy(spec, outdir):
    data = spec["data"]
    cats = data.get("categories", [])
    series = data.get("series", [])
    if not series:
        raise ValueError("chart has no series")
    cw = float(spec.get("export", {}).get("width_in", 6.0))
    ch = float(spec.get("export", {}).get("height_in", 4.0))
    dpi = int(spec.get("export", {}).get("dpi", 300))
    ctype = spec.get("chart_type", "bar")

    fig, ax = plt.subplots(figsize=(cw, ch), dpi=dpi)
    n = len(cats) if cats else len(series[0].get("values", []))
    x = np.arange(n)

    for si, s in enumerate(series):
        vals = s.get("values", [])
        if cats and len(vals) != n:
            raise ValueError(f"series '{s.get('name')}' length {len(vals)} != categories {n}")
        errs = s.get("errors")
        pos = x if ctype == "bar" else x + (si * 0.08 - 0.04 * (len(series) - 1))
        if ctype == "bar":
            ax.bar(x + (si - (len(series) - 1) / 2) * (0.8 / max(len(series), 1)),
                   vals, width=0.8 / max(len(series), 1),
                   label=s.get("name"), yerr=errs, capsize=3, alpha=0.9)
        elif ctype == "line":
            ax.plot(x, vals, marker="o", markersize=4, label=s.get("name"))
            if errs:
                ax.errorbar(x, vals, yerr=errs, fmt="none", ecolor="#444", capsize=3)
        elif ctype == "scatter":
            ax.scatter(pos, vals, s=28, label=s.get("name"))
        else:
            raise ValueError(f"unsupported chart_type for xy: {ctype}")

    if cats:
        ax.set_xticks(x)
        ax.set_xticklabels(cats, rotation=30, ha="right")
    ax.set_xlabel(spec.get("xlabel", ""))
    ax.set_ylabel(spec.get("ylabel", ""))
    if spec.get("title"):
        ax.set_title(spec["title"], fontsize=11, fontweight="bold")
    if len(series) > 1:
        ax.legend(fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(pad=0.6)


def _render_heatmap(spec, outdir):
    data = spec["data"]
    mat = np.array(data.get("matrix", []), dtype=float)
    if mat.size == 0:
        raise ValueError("heatmap matrix is empty")
    cw = float(spec.get("export", {}).get("width_in", 5.0))
    ch = float(spec.get("export", {}).get("height_in", 4.0))
    dpi = int(spec.get("export", {}).get("dpi", 300))
    fig, ax = plt.subplots(figsize=(cw, ch), dpi=dpi)
    im = ax.imshow(mat, aspect="auto", cmap="viridis")
    ax.set_xticks(range(mat.shape[1]))
    ax.set_xticklabels(data.get("col_labels", []), rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(mat.shape[0]))
    ax.set_yticklabels(data.get("row_labels", []), fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            ax.text(j, i, f"{mat[i, j]:.2g}", ha="center", va="center",
                    fontsize=7, color="white" if mat[i, j] > mat.mean() else "black")
    ax.set_xlabel(spec.get("xlabel", ""))
    ax.set_ylabel(spec.get("ylabel", ""))
    if spec.get("title"):
        ax.set_title(spec["title"], fontsize=11, fontweight="bold")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout(pad=0.6)


def render(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    fc.configure_matplotlib()
    ctype = spec.get("chart_type", "bar")
    if ctype == "heatmap":
        _render_heatmap(spec, outdir)
    else:
        _render_xy(spec, outdir)

    dpi = int(spec.get("export", {}).get("dpi", 300))
    svg = os.path.join(outdir, "figure.svg")
    png = os.path.join(outdir, "figure.png")
    pdf = os.path.join(outdir, "figure.pdf")
    plt.gcf().savefig(svg, format="svg")
    plt.gcf().savefig(png, format="png", dpi=dpi)
    plt.gcf().savefig(pdf, format="pdf")
    plt.close("all")

    prov = fc.build_provenance(spec, extra={"renderer": "render_chart.py",
                                             "chart_type": ctype})
    with open(os.path.join(outdir, "provenance.json"), "w", encoding="utf-8") as fh:
        json.dump(prov, fh, ensure_ascii=False, indent=2)
    return {"svg": svg, "png": png, "pdf": pdf, "chart_type": ctype}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("outdir")
    a = ap.parse_args(argv)
    with open(a.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    try:
        out = render(spec, a.outdir)
    except ValueError as e:
        print(f"[render_chart] ERROR: {e}", file=sys.stderr)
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
