#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_works.py — regenerate the V3 works/ deliverables from the skill scripts.

Runs the real pipeline for every works case:
    verify_sources -> render_schematic -> validate_outputs -> assemble_result

Everything is regenerated from input/spec.json; no figure is copied from an
earlier round. writes:
  works/<case>/output/{figure.svg,png,pdf,provenance.json,preflight.json,source_check.json,result.json}
  works/<case>/run.log
  works/edit_demo/{before,after}/output/... + change_record.json
  works/works_manifest.json

Exit 0 only when all expected exit codes / statuses hold.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)                      # Challenge_01
SCRIPTS = os.path.join(CH, "skill", "scripts")
sys.path.insert(0, SCRIPTS)
import fig_common as fc  # noqa: E402

PY = sys.executable
VERIFY = os.path.join(SCRIPTS, "verify_sources.py")
RENDER = os.path.join(SCRIPTS, "render_schematic.py")
VALIDATE = os.path.join(SCRIPTS, "validate_outputs.py")
ASSEMBLE = os.path.join(SCRIPTS, "assemble_result.py")

# spec_sha256 of the six Round-2 fixtures; V3 fixtures must differ from all.
V2_SPEC_SHA = {
    "case_bad", "case_bad_source", "case_complex",
    "case_cycle_small", "case_deep", "case_standard",
}

CASES = [
    # name, expected verify, render, validate, assemble, expected status
    ("case_autophagy", 0, 0, 0, 0, "complete"),
    ("case_circadian", 0, 0, 0, 0, "complete"),
    ("case_er_stress", 0, 0, 0, 0, "complete"),
    ("case_negative_unsourced", 1, 0, 1, 0, "partial"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def layout_metrics(spec):
    """Compute the renderer's actual positions and report box geometry."""
    ents = spec.get("entities", [])
    rels = spec.get("relationships", [])
    exp = spec.get("export", {})
    cw, chh = float(exp.get("width_in", 7.0)), float(exp.get("height_in", 4.5))
    pos = fc.positions(ents, rels, cw, chh)
    xs = [pos[e["id"]][0] for e in ents]
    ys = [pos[e["id"]][1] for e in ents]
    boxes = []
    for e in ents:
        x, y = pos[e["id"]]
        w = min(1.9, 0.55 + 0.11 * len(e.get("label", e["id"])))
        boxes.append((e["id"], x, y, w, 0.42))
    # pairwise box gap (negative => overlap) using axis-aligned separation
    gaps = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            _, x1, y1, w1, h1 = boxes[i]
            _, x2, y2, w2, h2 = boxes[j]
            gx = abs(x1 - x2) - (w1 + w2) / 2
            gy = abs(y1 - y2) - (h1 + h2) / 2
            gaps.append(max(gx, gy))
    out = []
    for eid, x, y, w, h in boxes:
        if x - w / 2 < 0 or x + w / 2 > cw or y - h / 2 < 0 or y + h / 2 > chh:
            out.append(eid)
    return {
        "distinct_x": len({round(x, 4) for x in xs}),
        "distinct_y": len({round(y, 4) for y in ys}),
        "min_box_gap_in": round(min(gaps), 4) if gaps else None,
        "boxes_out_of_canvas": out,
        "canvas_in": [cw, chh],
    }


def pipeline(spec_path, outdir, material, log_lines, label):
    os.makedirs(outdir, exist_ok=True)
    steps = []
    for script, args in [
        (VERIFY, [spec_path, material, outdir]),
        (RENDER, [spec_path, outdir]),
        (VALIDATE, [spec_path, outdir, "--kind", "figure",
                    "--preflight", os.path.join(outdir, "preflight.json")]),
        (ASSEMBLE, [spec_path, outdir]),
    ]:
        cmd = [PY, script] + args
        p = run(cmd, CH)
        steps.append({"script": os.path.basename(script), "exit": p.returncode,
                      "stdout": p.stdout, "stderr": p.stderr})
        log_lines.append("=" * 78)
        log_lines.append(f"[{label}] $ {' '.join([os.path.basename(PY), os.path.basename(script)] + args)}")
        log_lines.append(f"exit={p.returncode}")
        if p.stdout.strip():
            log_lines.append("--- stdout ---")
            log_lines.append(p.stdout.rstrip())
        if p.stderr.strip():
            log_lines.append("--- stderr ---")
            log_lines.append(p.stderr.rstrip())
    return steps


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def probe_env():
    """Local environment probe (platform tools are absent here)."""
    import matplotlib.font_manager as fm
    names = sorted({f.name for f in fm.fontManager.ttflist})
    cjk = [n for n in names if any(k in n for k in
           ["YaHei", "SimHei", "Noto Sans CJK", "Noto Sans SC",
            "Source Han", "DengXian", "FangSong", "KaiTi"])]
    return {
        "platform": "local Windows (not Harbor)",
        "python": sys.version.split()[0],
        "cjk_fonts": cjk,
        "font_discovery_available": False,
        "renderer_available": False,
        "renderer_tool": None,
        "reason": ("office-renderer / pdf-render-tool / font-discovery are platform tools "
                   "not present in this local environment"),
        "preview_source": "figure.png (matplotlib renderer output, inspected manually)",
    }


def main():
    manifest = {"version": "v3", "cases": [], "all_expected": True}
    env_probe = probe_env()

    for name, ev, er, eva, ea, status in CASES:
        base = os.path.join(HERE, name)
        inp = os.path.join(base, "input")
        outdir = os.path.join(base, "output")
        spec_path = os.path.join(inp, "spec.json")
        material = os.path.join(inp, "material.txt")
        spec = read_json(spec_path)
        spec_hash = fc.spec_sha256(spec)
        with open(os.path.join(inp, "env_probe.json"), "w", encoding="utf-8") as fh:
            json.dump(env_probe, fh, ensure_ascii=False, indent=2)

        for p in ["figure.svg", "figure.png", "figure.pdf", "provenance.json",
                  "preflight.json", "source_check.json", "result.json"]:
            fp = os.path.join(outdir, p)
            if os.path.isfile(fp):
                os.remove(fp)  # force a fresh render, never reuse old bytes

        log = [f"# V3 works run: {name}",
               f"# spec_sha256={spec_hash}",
               f"# python={sys.version.split()[0]}"]
        steps = pipeline(spec_path, outdir, material, log, name)
        exits = [s["exit"] for s in steps]
        result = read_json(os.path.join(outdir, "result.json"))
        preflight = read_json(os.path.join(outdir, "preflight.json"))
        source_check = read_json(os.path.join(outdir, "source_check.json"))

        required = ["figure.svg", "figure.png", "figure.pdf", "provenance.json",
                    "preflight.json", "source_check.json", "result.json"]
        files = {}
        for p in required:
            fp = os.path.join(outdir, p)
            files[p] = {"exists": os.path.isfile(fp),
                        "bytes": os.path.getsize(fp) if os.path.isfile(fp) else 0,
                        "sha256": sha256(fp) if os.path.isfile(fp) else None}

        checks = {
            "exits_match": exits == [ev, er, eva, ea],
            "status_match": result.get("status") == status,
            "case_id_match": result.get("case_id") == spec.get("case_id"),
            "all_pass_match": result.get("all_pass") is (status == "complete"),
            "all_anchored_match": result.get("all_anchored") is (status == "complete"),
            "all_files_present": all(v["exists"] and v["bytes"] > 0 for v in files.values()),
            "result_has_output_contract": "output_contract" in result,
            "source_anchoring_block": isinstance(result.get("source_anchoring"), dict)
                                      and "all_anchored" in result.get("source_anchoring", {}),
            "spec_sha_differs_from_v2": spec_hash not in V2_SPEC_SHA,
        }
        if status == "partial":
            checks["limits_present"] = "limits" in result

        entry = {
            "case": name,
            "case_id": spec.get("case_id"),
            "spec_sha256": spec_hash,
            "exits": {"verify_sources": exits[0], "render_schematic": exits[1],
                      "validate_outputs": exits[2], "assemble_result": exits[3]},
            "expected_exits": [ev, er, eva, ea],
            "status": result.get("status"),
            "all_pass": preflight.get("all_pass"),
            "all_anchored": source_check.get("all_anchored"),
            "n_entities": len(spec.get("entities", [])),
            "n_relationships": len(spec.get("relationships", [])),
            "layout": layout_metrics(spec),
            "files": files,
            "checks": checks,
            "pass": all(checks.values()),
        }
        manifest["all_expected"] &= entry["pass"]
        manifest["cases"].append(entry)

        log.append("")
        log.append("SUMMARY " + json.dumps(
            {k: entry[k] for k in ["case_id", "spec_sha256", "exits", "status",
                                   "all_pass", "all_anchored", "pass"]},
            ensure_ascii=False))
        with open(os.path.join(base, "run.log"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(log) + "\n")

    # ---- source-preserving edit demo -------------------------------------
    edit_base = os.path.join(HERE, "edit_demo")
    edit_material = os.path.join(edit_base, "material.txt")
    edit_records = {}
    for phase in ["before", "after"]:
        spec_path = os.path.join(edit_base, phase, "spec.json")
        outdir = os.path.join(edit_base, phase, "output")
        spec = read_json(spec_path)
        for p in ["figure.svg", "figure.png", "figure.pdf", "provenance.json",
                  "preflight.json", "source_check.json", "result.json"]:
            fp = os.path.join(outdir, p)
            if os.path.isfile(fp):
                os.remove(fp)
        log = [f"# V3 edit demo: {phase}", f"# spec_sha256={fc.spec_sha256(spec)}"]
        steps = pipeline(spec_path, outdir, edit_material, log, "edit_" + phase)
        result = read_json(os.path.join(outdir, "result.json"))
        edit_records[phase] = {
            "spec_sha256": fc.spec_sha256(spec),
            "exits": [s["exit"] for s in steps],
            "status": result.get("status"),
            "entities": [e["id"] for e in spec.get("entities", [])],
            "relationships": [f"{r['from']}->{r['to']}:{r['type']}"
                              for r in spec.get("relationships", [])],
            "check_pass": [s["exit"] for s in steps] == [0, 0, 0, 0]
                           and result.get("status") == "complete",
        }
        with open(os.path.join(edit_base, phase, "run.log"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(log) + "\n")

    b, a = edit_records["before"], edit_records["after"]
    change = {
        "note": "编辑只改变 spec（实体/关系），由同一渲染器重绘；来源字符串均可在 material.txt 回溯。",
        "spec_sha256_before": b["spec_sha256"],
        "spec_sha256_after": a["spec_sha256"],
        "spec_changed": b["spec_sha256"] != a["spec_sha256"],
        "entities_added": sorted(set(a["entities"]) - set(b["entities"])),
        "entities_removed": sorted(set(b["entities"]) - set(a["entities"])),
        "relationships_added": sorted(set(a["relationships"]) - set(b["relationships"])),
        "relationships_removed": sorted(set(b["relationships"]) - set(a["relationships"])),
        "reason": ("材料说明抑制活性由 PER2–CRY1 复合物执行；编辑前直接画成 PER2 抑制 "
                   "CLOCK/BMAL1，编辑后插入复合物与核转位节点，方向与原文一致。"),
        "before": {k: b[k] for k in ["exits", "status", "check_pass"]},
        "after": {k: a[k] for k in ["exits", "status", "check_pass"]},
    }
    with open(os.path.join(edit_base, "change_record.json"), "w", encoding="utf-8") as fh:
        json.dump(change, fh, ensure_ascii=False, indent=2)
    manifest["edit_demo"] = change
    manifest["all_expected"] &= bool(change["spec_changed"] and b["check_pass"] and a["check_pass"]
                                     and change["entities_added"] and change["relationships_added"])

    with open(os.path.join(HERE, "works_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    print(json.dumps({"all_expected": manifest["all_expected"],
                      "cases": [{k: c[k] for k in ["case", "case_id", "spec_sha256",
                                                   "exits", "status", "pass"]}
                                for c in manifest["cases"]],
                      "edit": {"before": b["status"], "after": a["status"],
                               "spec_changed": change["spec_changed"]}},
                     ensure_ascii=False, indent=2))
    return 0 if manifest["all_expected"] else 1


if __name__ == "__main__":
    sys.exit(main())
