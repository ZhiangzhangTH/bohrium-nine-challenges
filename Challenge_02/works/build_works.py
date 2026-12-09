#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_works.py — Challenge 02 V3 works generator (local evidence).

Regenerates four positive cases and one negative case with NEW synthetic
fixtures whose values differ from the V2 fixtures. Runs the real pipeline:

    verify_sources.py -> render_chart.py -> validate_outputs.py --kind chart
    -> assemble_result.py

Every positive case ends with figure.svg / figure.png / figure.pdf /
provenance.json / preflight.json / source_check.json / result.json.
The negative case (series length mismatch) must make render_chart.py exit 2;
validate_outputs.py then exits 1 and assemble_result.py writes status=partial.

Fixtures are authored for pipeline validation only. They are NOT the official
hidden cases and are NOT measured laboratory data.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # Challenge_02
SCRIPTS = os.path.join(ROOT, "skill", "scripts")
V2 = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "Bohrium_Round2",
                  "Challenge_02", "example_output")

VERIFY = os.path.join(SCRIPTS, "verify_sources.py")
RENDER = os.path.join(SCRIPTS, "render_chart.py")
VALIDATE = os.path.join(SCRIPTS, "validate_outputs.py")
ASSEMBLE = os.path.join(SCRIPTS, "assemble_result.py")

NOTICE = ("# Local synthetic fixture (authored 2026-12-09 for pipeline validation; "
          "not measured data, not an official hidden case).\n")


def bar_case():
    cats = ["0 mM", "50 mM", "100 mM", "150 mM"]
    series = [
        {"name": "CAT", "values": [12.4, 18.7, 27.3, 31.8],
         "errors": [1.1, 1.6, 2.2, 2.9],
         "source": "Table S1 | wheat_salinity | CAT_mean | 0,50,100,150 mM"},
        {"name": "POD", "values": [8.2, 11.5, 16.9, 21.4],
         "errors": [0.7, 0.9, 1.4, 1.8],
         "source": "Table S1 | wheat_salinity | POD_mean | 0,50,100,150 mM"},
        {"name": "SOD", "values": [45.6, 52.1, 61.8, 58.4],
         "errors": [3.2, 3.8, 4.5, 4.1],
         "source": "Table S1 | wheat_salinity | SOD_mean | 0,50,100,150 mM"},
    ]
    spec = {
        "case_id": "v3_bar_wheat_salinity",
        "chart_type": "bar",
        "title": "盐胁迫下小麦幼苗抗氧化酶活性",
        "xlabel": "NaCl 浓度",
        "ylabel": "酶活性 (U/mg protein)",
        "data": {"categories": cats, "series": series},
        "entities": [
            {"id": "series_CAT", "label": "CAT", "kind": "series",
             "source": series[0]["source"]},
            {"id": "series_POD", "label": "POD", "kind": "series",
             "source": series[1]["source"]},
            {"id": "series_SOD", "label": "SOD", "kind": "series",
             "source": series[2]["source"]},
        ],
        "relationships": [],
        "data_mapping": [
            {"glyph": "bar_height", "series": s["name"], "field": s["name"] + "_mean",
             "categories": cats, "source": s["source"]} for s in series
        ] + [
            {"glyph": "error_bar", "series": s["name"], "field": s["name"] + "_sd",
             "categories": cats, "source": s["source"].replace("_mean", "_sd")}
            for s in series
        ],
        "export": {"width_in": 6.4, "height_in": 4.2, "dpi": 300},
        "n_entities": 3, "n_relationships": 0,
    }
    material = NOTICE + """# Table S1 | wheat_salinity | antioxidant enzyme activity, mean +/- SD, n = 3
Table S1 | wheat_salinity | CAT_mean | 0,50,100,150 mM
Table S1 | wheat_salinity | CAT_sd | 0,50,100,150 mM
Table S1 | wheat_salinity | POD_mean | 0,50,100,150 mM
Table S1 | wheat_salinity | POD_sd | 0,50,100,150 mM
Table S1 | wheat_salinity | SOD_mean | 0,50,100,150 mM
Table S1 | wheat_salinity | SOD_sd | 0,50,100,150 mM
NaCl_mM,CAT_mean,CAT_sd,POD_mean,POD_sd,SOD_mean,SOD_sd
0,12.4,1.1,8.2,0.7,45.6,3.2
50,18.7,1.6,11.5,0.9,52.1,3.8
100,27.3,2.2,16.9,1.4,61.8,4.5
150,31.8,2.9,21.4,1.8,58.4,4.1
"""
    table = """NaCl_mM,CAT_mean,CAT_sd,POD_mean,POD_sd,SOD_mean,SOD_sd
0,12.4,1.1,8.2,0.7,45.6,3.2
50,18.7,1.6,11.5,0.9,52.1,3.8
100,27.3,2.2,16.9,1.4,61.8,4.5
150,31.8,2.9,21.4,1.8,58.4,4.1
"""
    return spec, material, table


def heatmap_case():
    rows = ["TaNAC29", "TaWRKY33", "TaDREB2", "TaHKT1;5", "TaSOS1", "TaNHX1"]
    cols = ["0 h", "6 h", "12 h", "24 h", "48 h"]
    matrix = [
        [0.0, 1.8, 3.1, 2.4, 0.9],
        [0.0, 2.3, 3.8, 3.0, 1.2],
        [0.0, 1.5, 2.7, 2.1, 0.6],
        [0.0, -0.8, -1.6, -2.2, -1.1],
        [0.0, 1.1, 2.0, 2.9, 1.7],
        [0.0, 0.7, 1.4, 2.3, 1.9],
    ]
    spec = {
        "case_id": "v3_heatmap_root_transcriptome",
        "chart_type": "heatmap",
        "title": "小麦根系转录组时间序列 (log2FC)",
        "xlabel": "胁迫时间",
        "ylabel": "基因",
        "data": {"matrix": matrix, "row_labels": rows, "col_labels": cols,
                 "source": "Table S2 | root_transcriptome | all rows and columns"},
        "entities": [
            {"id": "row_" + r.replace(";", "_").replace(".", "_"), "label": r,
             "kind": "row",
             "source": f"Table S2 | root_transcriptome | {r} | 0h,6h,12h,24h,48h"}
            for r in rows
        ],
        "relationships": [],
        "data_mapping": [
            {"glyph": "cell_color", "row": r, "field": "log2FC",
             "columns": cols,
             "source": f"Table S2 | root_transcriptome | {r} | 0h,6h,12h,24h,48h"}
            for r in rows
        ],
        "export": {"width_in": 6.0, "height_in": 4.6, "dpi": 300},
        "n_entities": len(rows), "n_relationships": 0,
    }
    src_lines = "\n".join(
        f"Table S2 | root_transcriptome | {r} | 0h,6h,12h,24h,48h" for r in rows)
    material = NOTICE + src_lines + """
gene,0h,6h,12h,24h,48h
TaNAC29,0.0,1.8,3.1,2.4,0.9
TaWRKY33,0.0,2.3,3.8,3.0,1.2
TaDREB2,0.0,1.5,2.7,2.1,0.6
TaHKT1;5,0.0,-0.8,-1.6,-2.2,-1.1
TaSOS1,0.0,1.1,2.0,2.9,1.7
TaNHX1,0.0,0.7,1.4,2.3,1.9
"""
    table = """gene,0h,6h,12h,24h,48h
TaNAC29,0.0,1.8,3.1,2.4,0.9
TaWRKY33,0.0,2.3,3.8,3.0,1.2
TaDREB2,0.0,1.5,2.7,2.1,0.6
TaHKT1;5,0.0,-0.8,-1.6,-2.2,-1.1
TaSOS1,0.0,1.1,2.0,2.9,1.7
TaNHX1,0.0,0.7,1.4,2.3,1.9
"""
    return spec, material, table


def line_case():
    cats = ["0 h", "2 h", "4 h", "6 h", "8 h", "10 h", "12 h"]
    series = [
        {"name": "WT", "values": [0.08, 0.15, 0.34, 0.62, 0.91, 1.18, 1.24],
         "errors": [0.01, 0.02, 0.03, 0.05, 0.06, 0.07, 0.08],
         "source": "Table S4 | growth_curve | WT_OD600 | 0,2,4,6,8,10,12 h"},
        {"name": "delta-sodA",
         "values": [0.08, 0.12, 0.21, 0.33, 0.45, 0.51, 0.49],
         "errors": [0.01, 0.01, 0.02, 0.03, 0.04, 0.04, 0.05],
         "source": "Table S4 | growth_curve | delta-sodA_OD600 | 0,2,4,6,8,10,12 h"},
        {"name": "delta-catA",
         "values": [0.08, 0.14, 0.28, 0.47, 0.66, 0.79, 0.81],
         "errors": [0.01, 0.02, 0.02, 0.04, 0.05, 0.06, 0.06],
         "source": "Table S4 | growth_curve | delta-catA_OD600 | 0,2,4,6,8,10,12 h"},
    ]
    spec = {
        "case_id": "v3_line_growth_curve",
        "chart_type": "line",
        "title": "不同菌株的生长曲线",
        "xlabel": "培养时间",
        "ylabel": "OD600",
        "data": {"categories": cats, "series": series},
        "entities": [
            {"id": "series_" + s["name"].replace("-", "_"), "label": s["name"],
             "kind": "series", "source": s["source"]} for s in series
        ],
        "relationships": [],
        "data_mapping": [
            {"glyph": "point_position", "series": s["name"], "field": s["name"] + "_OD600",
             "categories": cats, "source": s["source"]} for s in series
        ] + [
            {"glyph": "error_bar", "series": s["name"], "field": s["name"] + "_SD",
             "categories": cats, "source": s["source"].replace("_OD600", "_SD")}
            for s in series
        ],
        "export": {"width_in": 6.4, "height_in": 4.2, "dpi": 300},
        "n_entities": 3, "n_relationships": 0,
    }
    material = NOTICE + """# Table S4 | growth_curve | OD600, mean +/- SD, n = 3
Table S4 | growth_curve | WT_OD600 | 0,2,4,6,8,10,12 h
Table S4 | growth_curve | WT_SD | 0,2,4,6,8,10,12 h
Table S4 | growth_curve | delta-sodA_OD600 | 0,2,4,6,8,10,12 h
Table S4 | growth_curve | delta-sodA_SD | 0,2,4,6,8,10,12 h
Table S4 | growth_curve | delta-catA_OD600 | 0,2,4,6,8,10,12 h
Table S4 | growth_curve | delta-catA_SD | 0,2,4,6,8,10,12 h
time_h,WT_OD600,WT_SD,delta-sodA_OD600,delta-sodA_SD,delta-catA_OD600,delta-catA_SD
0,0.08,0.01,0.08,0.01,0.08,0.01
2,0.15,0.02,0.12,0.01,0.14,0.02
4,0.34,0.03,0.21,0.02,0.28,0.02
6,0.62,0.05,0.33,0.03,0.47,0.04
8,0.91,0.06,0.45,0.04,0.66,0.05
10,1.18,0.07,0.51,0.04,0.79,0.06
12,1.24,0.08,0.49,0.05,0.81,0.06
"""
    table = """time_h,WT_OD600,WT_SD,delta-sodA_OD600,delta-sodA_SD,delta-catA_OD600,delta-catA_SD
0,0.08,0.01,0.08,0.01,0.08,0.01
2,0.15,0.02,0.12,0.01,0.14,0.02
4,0.34,0.03,0.21,0.02,0.28,0.02
6,0.62,0.05,0.33,0.03,0.47,0.04
8,0.91,0.06,0.45,0.04,0.66,0.05
10,1.18,0.07,0.51,0.04,0.79,0.06
12,1.24,0.08,0.49,0.05,0.81,0.06
"""
    return spec, material, table


def scatter_case():
    cats = ["2", "4", "6", "8", "10", "12"]
    series = [
        {"name": "compound-A", "values": [6.1, 12.4, 23.8, 35.2, 44.7, 52.3],
         "source": "Table S3 | dose_response | compound-A_inhibition | 2,4,6,8,10,12 ug/mL"},
        {"name": "compound-B", "values": [3.2, 7.9, 15.6, 24.1, 31.8, 39.5],
         "source": "Table S3 | dose_response | compound-B_inhibition | 2,4,6,8,10,12 ug/mL"},
    ]
    spec = {
        "case_id": "v3_scatter_dose_response",
        "chart_type": "scatter",
        "title": "剂量-抑制率关系",
        "xlabel": "浓度 (ug/mL)",
        "ylabel": "抑制率 (%)",
        "data": {"categories": cats, "series": series},
        "entities": [
            {"id": "series_" + s["name"].replace("-", "_"), "label": s["name"],
             "kind": "series", "source": s["source"]} for s in series
        ],
        "relationships": [],
        "data_mapping": [
            {"glyph": "point_position", "series": s["name"], "field": "inhibition_%",
             "categories": cats, "source": s["source"]} for s in series
        ],
        "export": {"width_in": 5.8, "height_in": 4.2, "dpi": 300},
        "n_entities": 2, "n_relationships": 0,
        "notes": "concentrations are evenly spaced by 2 ug/mL, so categorical positions are proportional to dose",
    }
    material = NOTICE + """# Table S3 | dose_response | inhibition rate (%), single replicate series
Table S3 | dose_response | compound-A_inhibition | 2,4,6,8,10,12 ug/mL
Table S3 | dose_response | compound-B_inhibition | 2,4,6,8,10,12 ug/mL
concentration_ug_mL,compound-A_inhibition_pct,compound-B_inhibition_pct
2,6.1,3.2
4,12.4,7.9
6,23.8,15.6
8,35.2,24.1
10,44.7,31.8
12,52.3,39.5
"""
    table = """concentration_ug_mL,compound-A_inhibition_pct,compound-B_inhibition_pct
2,6.1,3.2
4,12.4,7.9
6,23.8,15.6
8,35.2,24.1
10,44.7,31.8
12,52.3,39.5
"""
    return spec, material, table


def negative_case():
    cats = ["0 mM", "100 mM", "200 mM"]
    series = [{"name": "APX", "values": [4.5, 9.8, 13.2],
               "errors": [0.4, 0.8, 1.1],
               "source": "UNSPECIFIED"}]
    spec = {
        "case_id": "v3_negative_missing_source",
        "chart_type": "bar",
        "title": "负例：实体来源缺失",
        "xlabel": "NaCl 浓度", "ylabel": "APX 活性 (U/mg protein)",
        "data": {"categories": cats, "series": series},
        "entities": [{"id": "series_APX", "label": "APX", "kind": "series",
                      "source": "UNSPECIFIED"}],
        "relationships": [],
        "data_mapping": [{"glyph": "bar_height", "series": "APX",
                          "field": "APX_mean", "categories": cats,
                          "source": "UNSPECIFIED"}],
        "export": {"width_in": 5.4, "height_in": 3.8, "dpi": 300},
        "n_entities": 1, "n_relationships": 0,
    }
    material = NOTICE + """# Table S6 | negative_missing_source | data present, source deliberately UNSPECIFIED
Table S6 | negative_missing_source | APX_mean | 0,100,200 mM
Table S6 | negative_missing_source | APX_sd | 0,100,200 mM
NaCl_mM,APX_mean,APX_sd
0,4.5,0.4
100,9.8,0.8
200,13.2,1.1
"""
    table = """NaCl_mM,APX_mean,APX_sd
0,4.5,0.4
100,9.8,0.8
200,13.2,1.1
"""
    return spec, material, table


CASES = [
    ("bar_wheat_salinity", bar_case, True),
    ("heatmap_root_transcriptome", heatmap_case, True),
    ("line_growth_curve", line_case, True),
    ("scatter_dose_response", scatter_case, True),
    ("negative_missing_source", negative_case, False),
]

V2_MAP = {
    "bar_wheat_salinity": "case_bar",
    "heatmap_root_transcriptome": "case_heatmap",
    "line_growth_curve": "case_line",
    "scatter_dose_response": "case_scatter",
}


def sha(path):
    if not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd):
    p = subprocess.run([sys.executable] + cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, p.stdout, p.stderr


def one(name, maker, positive):
    case_dir = os.path.join(HERE, name)
    if os.path.isdir(case_dir):
        shutil.rmtree(case_dir)
    os.makedirs(case_dir)
    spec, material, table = maker()
    spec_path = os.path.join(case_dir, "spec.json")
    mat_path = os.path.join(case_dir, "source_material.txt")
    with open(spec_path, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=2)
    with open(mat_path, "w", encoding="utf-8") as fh:
        fh.write(material)
    with open(os.path.join(case_dir, "input_table.csv"), "w", encoding="utf-8") as fh:
        fh.write(table)

    log = [f"case={name}", f"spec={spec_path}", f"material={mat_path}",
           "pipeline=verify_sources -> render_chart -> validate_outputs --kind chart -> assemble_result"]
    vr, vo, ve = run([VERIFY, spec_path, mat_path, case_dir])
    log.append(f"verify_sources exit={vr}\n{vo.strip()}")
    rr, ro, rerr = run([RENDER, spec_path, case_dir])
    log.append(f"render_chart exit={rr}\n{ro.strip()}\n{rerr.strip()}")
    vv, vvo, vve = run([VALIDATE, spec_path, case_dir, "--kind", "chart",
                        "--preflight", os.path.join(case_dir, "preflight.json")])
    log.append(f"validate_outputs exit={vv}\n{vvo.strip()}")
    ar, ao, ae = run([ASSEMBLE, spec_path, case_dir])
    log.append(f"assemble_result exit={ar}\n{ao.strip()}")
    with open(os.path.join(case_dir, "run_log.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n\n".join(log) + "\n")
    status = None
    rj = os.path.join(case_dir, "result.json")
    if os.path.isfile(rj):
        with open(rj, encoding="utf-8") as fh:
            status = json.load(fh).get("status")
    print(f"{name}: verify={vr} render={rr} "
          f"validate={vv} assemble={ar} status={status}")
    return {"name": name, "positive": positive, "verify_exit": vr,
            "render_exit": rr, "validate_exit": vv,
            "assemble_exit": ar, "status": status,
            "render_error": (rerr or "").strip().splitlines()[-1:] or [""]}


def main():
    summary = []
    for name, maker, positive in CASES:
        summary.append(one(name, maker, positive))

    manifest = {"generated_at": datetime.now(timezone.utc).isoformat(),
                "fixture_kind": "local synthetic fixtures; not official cases",
                "cases": summary, "files": {}, "v2_comparison": []}
    for name, _maker, _pos in CASES:
        d = os.path.join(HERE, name)
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p):
                manifest["files"][f"{name}/{f}"] = {
                    "bytes": os.path.getsize(p), "sha256": sha(p)}
    for v3name, v2name in V2_MAP.items():
        for art in ["figure.svg", "figure.png", "figure.pdf", "provenance.json",
                    "result.json"]:
            p3 = os.path.join(HERE, v3name, art)
            p2 = os.path.join(V2, v2name, art)
            h3, h2 = sha(p3), sha(p2)
            manifest["v2_comparison"].append({
                "v3_case": v3name, "v2_case": v2name, "artifact": art,
                "v3_sha256": h3, "v2_sha256": h2,
                "both_present": bool(h3 and h2),
                "sha256_equal": (h3 == h2) if (h3 and h2) else None})
    with open(os.path.join(HERE, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    print("manifest ->", os.path.join(HERE, "MANIFEST.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
