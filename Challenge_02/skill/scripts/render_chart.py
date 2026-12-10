#!/usr/bin/env python3
"""Deterministic editable chart renderer with an artist-level audit manifest.

The manifest reads values back from Matplotlib artists (bars, points, heatmap
array and error-bar segments), never from pixels. Binary floating-point noise in
segment arithmetic is normalised to 12 significant digits for Decimal comparison.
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


def clean_number(value):
    return float(f"{float(value):.12g}")


def error_values(errorbar):
    """Read symmetric y-error magnitudes from the vertical LineCollection."""
    if errorbar is None:
        return []
    collections = errorbar.lines[2]
    if not collections:
        return []
    segments = collections[0].get_segments()
    return [clean_number(abs(segment[1][1] - segment[0][1]) / 2) for segment in segments]


def render_xy(spec):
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
    glyphs = []

    for si, series_spec in enumerate(series):
        name = series_spec.get("name")
        vals = series_spec.get("values", [])
        if cats and len(vals) != n:
            raise ValueError(f"series '{name}' length {len(vals)} != categories {n}")
        errs = series_spec.get("errors")
        pos = x + (si * 0.08 - 0.04 * (len(series) - 1))
        errorbar = None
        if ctype == "bar":
            positions = x + (si - (len(series) - 1) / 2) * (0.8 / max(len(series), 1))
            bars = ax.bar(positions, vals, width=0.8 / max(len(series), 1),
                          label=name, alpha=0.9)
            if spec.get("show_values"):
                ax.bar_label(bars, fmt="%.12g", padding=2, fontsize=8)
            values = [clean_number(patch.get_height()) for patch in bars.patches]
            if errs:
                errorbar = ax.errorbar(positions, vals, yerr=errs, fmt="none",
                                       ecolor="#444", capsize=3)
        elif ctype == "line":
            line, = ax.plot(x, vals, marker="o", markersize=4, label=name)
            values = [clean_number(v) for v in line.get_ydata()]
            if errs:
                errorbar = ax.errorbar(x, vals, yerr=errs, fmt="none",
                                       ecolor="#444", capsize=3)
        elif ctype == "scatter":
            points = ax.scatter(pos, vals, s=28, label=name)
            values = [clean_number(pair[1]) for pair in points.get_offsets()]
            if errs:
                errorbar = ax.errorbar(pos, vals, yerr=errs, fmt="none",
                                       ecolor="#444", capsize=3)
        else:
            raise ValueError(f"unsupported chart_type for xy: {ctype}")
        glyphs.append({"channel": "y", "series": name, "values": values})
        if errs:
            glyphs.append({"channel": "y_error", "series": name,
                           "values": error_values(errorbar)})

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
    return fig, ax, glyphs, {}


def render_heatmap(spec):
    data = spec["data"]
    mat = np.array(data.get("matrix", []), dtype=float)
    if mat.size == 0:
        raise ValueError("heatmap matrix is empty")
    cw = float(spec.get("export", {}).get("width_in", 5.0))
    ch = float(spec.get("export", {}).get("height_in", 4.0))
    dpi = int(spec.get("export", {}).get("dpi", 300))
    fig, ax = plt.subplots(figsize=(cw, ch), dpi=dpi)
    image = ax.imshow(mat, aspect="auto", cmap="viridis")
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
    colorbar = fig.colorbar(image, ax=ax, shrink=0.8)
    colorbar.set_label(spec.get("colorbar_label", ""))
    fig.tight_layout(pad=0.6)
    glyphs = [{"channel": "color", "series": None,
               "values": [clean_number(v) for v in np.asarray(image.get_array()).ravel()]}]
    return fig, ax, glyphs, {"colorbar_label": colorbar.ax.get_ylabel()}


def manifest_for(spec, ax, glyphs, extra_axes):
    legend_labels = []
    legend = ax.get_legend()
    if legend is not None:
        legend_labels = [text.get_text() for text in legend.get_texts()]
    return {
        "spec_sha256": fc.spec_sha256(spec),
        "glyphs": glyphs,
        "axes": {
            "title": ax.get_title(), "xlabel": ax.get_xlabel(), "ylabel": ax.get_ylabel(),
            "xtick_labels": [text.get_text() for text in ax.get_xticklabels()],
            **extra_axes,
        },
        "legend_labels": legend_labels,
        "value_origin": "Matplotlib artist geometry/arrays; no pixel digitisation",
    }


def render(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    fc.configure_matplotlib()
    ctype = spec.get("chart_type", "bar")
    if ctype == "heatmap":
        fig, ax, glyphs, extra_axes = render_heatmap(spec)
    else:
        fig, ax, glyphs, extra_axes = render_xy(spec)
    dpi = int(spec.get("export", {}).get("dpi", 300))
    paths = {ext: os.path.join(outdir, "figure." + ext) for ext in ("svg", "png", "pdf")}
    fig.savefig(paths["svg"], format="svg")
    fig.savefig(paths["png"], format="png", dpi=dpi)
    fig.savefig(paths["pdf"], format="pdf")
    manifest = manifest_for(spec, ax, glyphs, extra_axes)
    plt.close(fig)
    with open(os.path.join(outdir, "render_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    prov = fc.build_provenance(spec, extra={"renderer": "render_chart.py",
                                             "chart_type": ctype,
                                             "render_manifest": "render_manifest.json"})
    with open(os.path.join(outdir, "provenance.json"), "w", encoding="utf-8") as fh:
        json.dump(prov, fh, ensure_ascii=False, indent=2)
    return {"svg": paths["svg"], "png": paths["png"], "pdf": paths["pdf"],
            "manifest": os.path.join(outdir, "render_manifest.json"), "chart_type": ctype}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("outdir")
    args = ap.parse_args(argv)
    with open(args.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    try:
        out = render(spec, args.outdir)
    except ValueError as exc:
        print(f"[render_chart] ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as exc:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
