#!/usr/bin/env python3
"""Audit source-table fidelity, units, visual mappings, and rendered artists.

Usage:
  python chart_audit.py SPEC OUTDIR --stage source|full [--source-table CSV]

V4 source rows are one-based *data* rows (the CSV header is row zero).  The
source stage must pass before rendering.  The full stage additionally compares
values extracted from Matplotlib artists in render_manifest.json; it does not
infer numbers from pixels.  Raster-only inputs are blocked, never digitised by
guessing.  All numeric comparisons use Decimal and require finite values.
"""

from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
import sys

import fig_common as fc

RASTER_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".tif", ".tiff", ".bmp"}
NUMERIC_CHANNELS = {"y", "y_error", "color"}


def load_json(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decimal_value(value):
    if isinstance(value, bool) or value is None:
        raise InvalidOperation("boolean/null is not numeric")
    result = Decimal(str(value).strip())
    if not result.is_finite():
        raise InvalidOperation("non-finite number")
    return result


def numeric_lists_equal(expected, actual):
    if not isinstance(expected, list) or not isinstance(actual, list):
        return False
    if len(expected) != len(actual):
        return False
    for left, right in zip(expected, actual):
        if isinstance(left, list) or isinstance(right, list):
            if not numeric_lists_equal(left, right):
                return False
        else:
            try:
                if decimal_value(left) != decimal_value(right):
                    return False
            except (InvalidOperation, ValueError):
                return False
    return True


def flatten(values):
    for value in values:
        if isinstance(value, list):
            yield from flatten(value)
        else:
            yield value


class Audit:
    def __init__(self):
        self.checks = []
        self.bindings = []

    def check(self, group, name, passed, required=None, measured=None, detail=None):
        item = {"group": group, "name": name, "pass": bool(passed),
                "required": required, "measured": measured}
        if detail:
            item["detail"] = detail
        self.checks.append(item)
        return bool(passed)

    def group_pass(self, group):
        selected = [c["pass"] for c in self.checks if c["group"] == group]
        return bool(selected) and all(selected)


def resolve_source(spec, spec_path, override=None):
    table = spec.get("source_table") or spec.get("data", {}).get("source_table") or {}
    candidate = override or table.get("path")
    if not candidate:
        return table, None
    if os.path.isabs(candidate):
        return table, candidate
    beside_spec = os.path.join(os.path.dirname(os.path.abspath(spec_path)), candidate)
    if os.path.isfile(beside_spec):
        return table, beside_spec
    return table, os.path.abspath(candidate)


def read_table(path, fmt):
    delimiter = "\t" if str(fmt).lower() in {"tsv", "tab"} else ","
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh, delimiter=delimiter))
    while rows and not rows[-1]:
        rows.pop()
    if not rows:
        raise ValueError("source table is empty")
    return rows[0], rows[1:]


def mapping_for(mappings, channel, series=None):
    found = [m for m in mappings if m.get("channel") == channel
             and m.get("series") == series]
    return found[0] if len(found) == 1 else None


def valid_rows(rows, n_rows):
    return (isinstance(rows, list) and bool(rows)
            and all(isinstance(r, int) and not isinstance(r, bool) and 1 <= r <= n_rows
                    for r in rows))


def add_binding(audit, mapping, expected, source_rows, header, rows, group="data_fidelity"):
    field = mapping.get("field")
    series = mapping.get("series")
    channel = mapping.get("channel")
    record = {"glyph": mapping.get("glyph"), "channel": channel,
              "series": series, "field": field, "source_rows": source_rows,
              "unit": mapping.get("unit"), "spec_values": expected,
              "source_cells": [], "pass": False}
    if field not in header:
        audit.check(group, f"source column exists: {field}", False,
                    required="declared mapping field", measured="missing")
        record["error"] = "source column missing"
        audit.bindings.append(record)
        return False
    if not valid_rows(source_rows, len(rows)):
        audit.check(group, f"valid source rows for {channel}/{series or field}", False,
                    required=f"1..{len(rows)}", measured=source_rows)
        record["error"] = "invalid source rows"
        audit.bindings.append(record)
        return False
    col = header.index(field)
    raw = [rows[r - 1][col] for r in source_rows]
    record["source_cells"] = [{"row": r, "column": field, "raw": rows[r - 1][col]}
                              for r in source_rows]
    record["source_values"] = raw
    ok = numeric_lists_equal(expected, raw) if channel in NUMERIC_CHANNELS else list(expected) == raw
    record["pass"] = ok
    if not ok:
        record["error"] = "source values differ from spec values"
    audit.check(group, f"values match source: {channel}/{series or field}", ok,
                required=expected, measured=raw)
    audit.bindings.append(record)
    return ok


def audit_units(spec, audit, header, rows):
    table = spec.get("source_table") or spec.get("data", {}).get("source_table") or {}
    columns = table.get("columns", [])
    declared = {c.get("name"): c for c in columns if isinstance(c, dict)}
    mappings = spec.get("data_mapping", [])
    for mapping in mappings:
        field = mapping.get("field")
        channel = mapping.get("channel")
        unit = str(mapping.get("unit") or "").strip()
        column_unit = str(declared.get(field, {}).get("unit") or "").strip()
        same = unit == column_unit
        audit.check("units", f"mapping/column unit agree: {field}/{channel}", same,
                    required=column_unit, measured=unit)
        needs_unit = channel in NUMERIC_CHANNELS
        if channel == "x":
            source_rows = mapping.get("source_rows", [])
            try:
                if field in header and valid_rows(source_rows, len(rows)):
                    col = header.index(field)
                    for r in source_rows:
                        decimal_value(rows[r - 1][col])
                    needs_unit = True
            except (InvalidOperation, ValueError):
                needs_unit = False
        audit.check("units", f"unit declared: {field}/{channel}",
                    (bool(unit) if needs_unit else True),
                    required="non-empty unit; use '1' for dimensionless" if needs_unit else "optional",
                    measured=unit or None)

    if spec.get("chart_type") != "heatmap":
        y_units = {str(m.get("unit") or "").strip() for m in mappings
                   if m.get("channel") in {"y", "y_error"}}
        data_unit = str(spec.get("data", {}).get("unit") or "").strip()
        audit.check("units", "single common y unit", len(y_units) == 1 and data_unit in y_units,
                    required=data_unit, measured=sorted(y_units))
        audit.check("units", "y unit visible in axis label",
                    data_unit == "1" or (bool(data_unit) and data_unit in spec.get("ylabel", "")),
                    required=data_unit, measured=spec.get("ylabel", ""))
        xmap = mapping_for(mappings, "x")
        if xmap:
            xunit = str(xmap.get("unit") or "").strip()
            audit.check("units", "x unit visible in axis label",
                        not xunit or xunit == "1" or xunit in spec.get("xlabel", ""),
                        required=xunit or "categorical", measured=spec.get("xlabel", ""))
        for series in spec.get("data", {}).get("series", []):
            if series.get("errors") is not None:
                emap = mapping_for(mappings, "y_error", series.get("name"))
                audit.check("units", f"error meaning declared: {series.get('name')}",
                            bool(emap and emap.get("error_type")),
                            required="SD/SE/CI/etc. copied from source",
                            measured=(emap or {}).get("error_type"))
    else:
        cmap = mapping_for(mappings, "color")
        unit = str((cmap or {}).get("unit") or spec.get("data", {}).get("unit") or "").strip()
        label = spec.get("colorbar_label", "")
        audit.check("units", "heatmap unit visible in colorbar label",
                    unit == "1" or (bool(unit) and unit in label),
                    required=unit, measured=label)


def audit_xy(spec, audit, header, rows):
    data = spec.get("data", {})
    mappings = spec.get("data_mapping", [])
    categories = data.get("categories", [])
    series_list = data.get("series", [])
    audit.check("mapping", "series present", bool(series_list), measured=len(series_list))
    xmap = mapping_for(mappings, "x")
    audit.check("mapping", "exactly one x/category mapping", xmap is not None,
                required="channel=x, series=null", measured=xmap)
    if xmap:
        audit.check("mapping", "x field agrees with data.category_field",
                    xmap.get("field") == data.get("category_field"),
                    required=data.get("category_field"), measured=xmap.get("field"))
        add_binding(audit, xmap, categories, xmap.get("source_rows"), header, rows)
        audit.check("mapping", "x mapping rows agree with data.source_rows",
                    xmap.get("source_rows") == data.get("source_rows"),
                    required=data.get("source_rows"), measured=xmap.get("source_rows"))

    names = [s.get("name") for s in series_list]
    audit.check("mapping", "series names unique and non-empty",
                all(names) and len(set(names)) == len(names), measured=names)
    for series in series_list:
        name = series.get("name")
        values = series.get("values", [])
        errors = series.get("errors")
        ymap = mapping_for(mappings, "y", name)
        audit.check("mapping", f"exactly one y mapping: {name}", ymap is not None)
        expected_glyph = {"bar": "bar_height", "line": "point_y", "scatter": "point_y"}.get(
            spec.get("chart_type"), "point_y")
        if ymap:
            audit.check("mapping", f"glyph/channel agree: {name}",
                        ymap.get("glyph") == expected_glyph,
                        required=expected_glyph, measured=ymap.get("glyph"))
            audit.check("mapping", f"value_field agrees with mapping: {name}",
                        series.get("value_field") == ymap.get("field"),
                        required=series.get("value_field"), measured=ymap.get("field"))
            add_binding(audit, ymap, values, ymap.get("source_rows"), header, rows)
            audit.check("data_fidelity", f"value length matches categories: {name}",
                        len(values) == len(categories), required=len(categories), measured=len(values))
        if errors is not None:
            emap = mapping_for(mappings, "y_error", name)
            audit.check("mapping", f"exactly one error mapping: {name}", emap is not None)
            audit.check("data_fidelity", f"error length matches values: {name}",
                        isinstance(errors, list) and len(errors) == len(values),
                        required=len(values), measured=len(errors) if isinstance(errors, list) else None)
            try:
                non_negative = all(decimal_value(v) >= 0 for v in errors)
            except (InvalidOperation, ValueError):
                non_negative = False
            audit.check("data_fidelity", f"errors finite and non-negative: {name}", non_negative)
            if emap:
                audit.check("mapping", f"error_field agrees with mapping: {name}",
                            series.get("error_field") == emap.get("field"),
                            required=series.get("error_field"), measured=emap.get("field"))
                add_binding(audit, emap, errors, emap.get("source_rows"), header, rows)
        else:
            audit.check("mapping", f"no orphan error mapping: {name}",
                        mapping_for(mappings, "y_error", name) is None)


def audit_heatmap(spec, audit, header, rows):
    data = spec.get("data", {})
    matrix = data.get("matrix", [])
    row_labels = data.get("row_labels", [])
    col_labels = data.get("col_labels", [])
    shape_ok = (isinstance(matrix, list) and bool(matrix)
                and len(matrix) == len(row_labels)
                and all(isinstance(r, list) and len(r) == len(col_labels) for r in matrix))
    audit.check("data_fidelity", "heatmap matrix/label dimensions", shape_ok,
                required=[len(row_labels), len(col_labels)],
                measured=[len(matrix), sorted({len(r) for r in matrix if isinstance(r, list)})])
    try:
        finite = all(decimal_value(v) == decimal_value(v) for v in flatten(matrix))
    except (InvalidOperation, ValueError):
        finite = False
    audit.check("data_fidelity", "heatmap cells finite numeric", finite)
    mappings = spec.get("data_mapping", [])
    cmap = mapping_for(mappings, "color")
    audit.check("mapping", "exactly one heatmap colour mapping", cmap is not None)
    if not cmap or not shape_ok:
        return
    source_rows = cmap.get("source_rows")
    rows_shape = (isinstance(source_rows, list) and len(source_rows) == len(matrix)
                  and all(isinstance(r, list) and len(r) == len(col_labels) for r in source_rows))
    audit.check("mapping", "heatmap source-row matrix has same shape", rows_shape)
    if not rows_shape:
        return
    audit.check("mapping", "heatmap value_field agrees with data.value_field",
                cmap.get("field") == data.get("value_field"),
                required=data.get("value_field"), measured=cmap.get("field"))
    flat_rows = [r for row in source_rows for r in row]
    add_binding(audit, cmap, matrix, flat_rows, header, rows)
    # The binding above compares a nested expected matrix with a flat source list;
    # replace that record/check with the correct flattened comparison.
    audit.checks.pop()
    record = audit.bindings[-1]
    flat_expected = list(flatten(matrix))
    record["spec_values"] = matrix
    record["source_values_flat"] = record.get("source_values")
    ok = numeric_lists_equal(flat_expected, record.get("source_values", []))
    record["pass"] = ok
    if not ok:
        record["error"] = "source values differ from matrix"
    audit.check("data_fidelity", "heatmap values match source cells", ok,
                required=flat_expected, measured=record.get("source_values"))
    row_field, col_field = data.get("row_field"), data.get("col_field")
    labels_ok = row_field in header and col_field in header
    label_cells = []
    if labels_ok:
        ri, ci = header.index(row_field), header.index(col_field)
        for i, j, r in ((i, j, source_rows[i][j])
                        for i in range(len(row_labels)) for j in range(len(col_labels))):
            if not isinstance(r, int) or not (1 <= r <= len(rows)):
                labels_ok = False
                continue
            observed = [rows[r - 1][ri], rows[r - 1][ci]]
            expected = [row_labels[i], col_labels[j]]
            label_cells.append({"row": r, "expected": expected, "observed": observed,
                                "pass": expected == observed})
            labels_ok = labels_ok and expected == observed
    audit.check("mapping", "heatmap row/column labels match source", labels_ok,
                measured=label_cells)
    audit.bindings[-1]["label_cells"] = label_cells


def audit_manifest(spec, audit, outdir):
    path = os.path.join(outdir, "render_manifest.json")
    if not os.path.isfile(path):
        audit.check("visual_mapping", "render manifest exists", False)
        return
    try:
        manifest = load_json(path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        audit.check("visual_mapping", "render manifest readable", False, measured=str(exc))
        return
    audit.check("visual_mapping", "manifest belongs to current spec",
                manifest.get("spec_sha256") == fc.spec_sha256(spec),
                required=fc.spec_sha256(spec), measured=manifest.get("spec_sha256"))
    glyphs = manifest.get("glyphs", [])
    for binding in audit.bindings:
        channel, series = binding.get("channel"), binding.get("series")
        if channel == "x":
            continue
        candidates = [g for g in glyphs if g.get("channel") == channel
                      and g.get("series") == series]
        ok = len(candidates) == 1
        audit.check("visual_mapping", f"one rendered artist mapping: {channel}/{series or 'matrix'}", ok,
                    required=1, measured=len(candidates))
        if ok:
            actual = candidates[0].get("values")
            expected = binding.get("spec_values")
            same = numeric_lists_equal(expected, actual)
            audit.check("visual_mapping", f"artist values equal source-bound spec: {channel}/{series or 'matrix'}",
                        same, required=expected, measured=actual)
    axes = manifest.get("axes", {})
    for key, spec_key in (("title", "title"), ("xlabel", "xlabel"), ("ylabel", "ylabel")):
        audit.check("visual_mapping", f"rendered {key} matches spec",
                    axes.get(key, "") == spec.get(spec_key, ""),
                    required=spec.get(spec_key, ""), measured=axes.get(key))
    if spec.get("chart_type") == "heatmap":
        audit.check("visual_mapping", "rendered colorbar label matches spec",
                    axes.get("colorbar_label", "") == spec.get("colorbar_label", ""),
                    required=spec.get("colorbar_label", ""), measured=axes.get("colorbar_label"))
        expected_ticks = spec.get("data", {}).get("col_labels", [])
    else:
        expected_ticks = spec.get("data", {}).get("categories", [])
    audit.check("visual_mapping", "rendered x tick labels match source categories",
                axes.get("xtick_labels", []) == expected_ticks,
                required=expected_ticks, measured=axes.get("xtick_labels"))
    series_names = [s.get("name") for s in spec.get("data", {}).get("series", [])]
    expected_legend = series_names if len(series_names) > 1 else []
    audit.check("visual_mapping", "legend labels preserve series order",
                manifest.get("legend_labels", []) == expected_legend,
                required=expected_legend, measured=manifest.get("legend_labels"))


def run_audit(spec, spec_path, outdir, stage="source", source_override=None):
    audit = Audit()
    table, path = resolve_source(spec, spec_path, source_override)
    source_info = {"declared_path": table.get("path"), "resolved_name": os.path.basename(path) if path else None}
    modality = str(spec.get("source_material_type") or "table").lower()
    raster_only = modality in {"raster", "bitmap", "image", "raster_only"}
    if path:
        raster_only = raster_only or os.path.splitext(path)[1].lower() in RASTER_EXT
    if raster_only and (not path or os.path.splitext(path)[1].lower() in RASTER_EXT):
        audit.check("data_fidelity", "machine-readable source table available", False,
                    required="CSV/TSV with columns and values",
                    measured=os.path.basename(path) if path else modality,
                    detail="Raster-only input cannot be converted to data without a verified table; no values were guessed.")
        report = finish(spec, audit, stage, source_info, blocked=True)
        write_reports(report, audit.bindings, outdir)
        return report
    if not path or not os.path.isfile(path):
        audit.check("data_fidelity", "machine-readable source table exists", False,
                    required="existing CSV/TSV", measured=path)
        report = finish(spec, audit, stage, source_info, blocked=False)
        write_reports(report, audit.bindings, outdir)
        return report

    try:
        header, rows = read_table(path, table.get("format", "csv"))
    except (OSError, ValueError, csv.Error, UnicodeError) as exc:
        audit.check("data_fidelity", "source table readable", False, measured=str(exc))
        report = finish(spec, audit, stage, source_info, blocked=False)
        write_reports(report, audit.bindings, outdir)
        return report

    source_info.update({"sha256": sha256_file(path), "format": table.get("format", "csv"),
                        "row_count": len(rows), "column_names": header})
    columns = table.get("columns", [])
    expected_header = [c.get("name") for c in columns if isinstance(c, dict)]
    audit.check("data_fidelity", "column names and order match declaration",
                bool(expected_header) and header == expected_header,
                required=expected_header, measured=header)
    audit.check("data_fidelity", "column names non-empty and unique",
                all(h.strip() for h in header) and len(set(header)) == len(header), measured=header)
    audit.check("data_fidelity", "row count matches declaration",
                table.get("row_count") == len(rows), required=table.get("row_count"), measured=len(rows))
    widths = sorted({len(r) for r in rows})
    audit.check("data_fidelity", "every source row has every declared column",
                widths == [len(header)], required=len(header), measured=widths)
    if table.get("sha256"):
        audit.check("data_fidelity", "source table SHA-256 matches declaration",
                    table.get("sha256") == source_info["sha256"],
                    required=table.get("sha256"), measured=source_info["sha256"])

    if all(h in header for h in expected_header) and widths == [len(header)]:
        if spec.get("chart_type") == "heatmap":
            audit_heatmap(spec, audit, header, rows)
        else:
            audit_xy(spec, audit, header, rows)
        audit_units(spec, audit, header, rows)
    if stage == "full":
        audit_manifest(spec, audit, outdir)
    report = finish(spec, audit, stage, source_info, blocked=False)
    write_reports(report, audit.bindings, outdir)
    return report


def finish(spec, audit, stage, source_info, blocked):
    groups = {name: audit.group_pass(name) for name in
              ("data_fidelity", "mapping", "units", "visual_mapping")}
    if stage == "source":
        groups.pop("visual_mapping", None)
    return {"case_id": spec.get("case_id"), "schema_version": "chart_audit/v4",
            "stage": stage, "status": "blocked" if blocked else ("pass" if all(c["pass"] for c in audit.checks) else "fail"),
            "all_pass": bool(audit.checks) and all(c["pass"] for c in audit.checks),
            "source_table": source_info, "group_pass": groups,
            "n_source_rows": source_info.get("row_count"),
            "n_source_columns": len(source_info.get("column_names") or []),
            "n_bindings": len(audit.bindings),
            "n_source_cells": sum(len(b.get("source_cells", [])) for b in audit.bindings),
            "checks": audit.checks,
            "note": "Decimal source/artist comparisons; no pixel digitisation and no statistical-method certification."}


def write_reports(report, bindings, outdir):
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "data_audit.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    resolved = {"case_id": report.get("case_id"), "row_convention": "one-based data rows; header excluded",
                "source_table": report.get("source_table"), "all_pass": report.get("all_pass"),
                "bindings": bindings}
    with open(os.path.join(outdir, "data_mapping_resolved.json"), "w", encoding="utf-8") as fh:
        json.dump(resolved, fh, ensure_ascii=False, indent=2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("outdir")
    ap.add_argument("--stage", choices=["source", "full"], default="full")
    ap.add_argument("--source-table")
    args = ap.parse_args(argv)
    try:
        spec = load_json(args.spec)
        report = run_audit(spec, args.spec, args.outdir, args.stage, args.source_table)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[chart_audit] invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
