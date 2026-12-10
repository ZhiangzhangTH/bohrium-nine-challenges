#!/usr/bin/env python3
"""validate_outputs.py <spec.json> <outdir> [--kind figure|chart|abstract|pptx]

Independent mechanical preflight checker shared by all nine challenges.
Inspects ACTUAL generated files and writes preflight.json with
required/measured/pass fields + all_pass. It does NOT certify scientific
correctness; it verifies mechanical consistency (files exist, editable text,
DPI, provenance coverage, pptx structure).
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import fig_common as fc


def check(name, passed, required=None, measured=None):
    return {"name": name, "pass": bool(passed),
            "required": required, "measured": measured}


def exists(p):
    return os.path.isfile(p) and os.path.getsize(p) > 0


ROLE_ALIASES = {
    "problem": {"problem", "question", "background", "问题", "科学问题", "背景"},
    "method": {"method", "methods", "approach", "方法", "方案", "研究方案"},
    "result": {"result", "results", "finding", "findings", "结果", "主要结果", "量化"},
    "conclusion": {"conclusion", "conclusions", "outlook", "结论", "结论与意义"},
}


def missing_roles(panels):
    """Return the four-element roles (problem/method/result/conclusion) absent
    from the panel list. Roles are matched case-insensitively against aliases."""
    seen = {str(p.get("role", "")).strip().lower() for p in panels}
    return [k for k, aliases in ROLE_ALIASES.items()
            if not (seen & {a.lower() for a in aliases})]


def validate_figure(spec, outdir):
    checks = []
    svg = os.path.join(outdir, "figure.svg")
    png = os.path.join(outdir, "figure.png")
    pdf = os.path.join(outdir, "figure.pdf")
    prov = os.path.join(outdir, "provenance.json")
    for name, p in [("figure.svg", svg), ("figure.png", png),
                    ("figure.pdf", pdf), ("provenance.json", prov)]:
        checks.append(check(f"{name} exists", exists(p)))

    ents = spec.get("entities", [])
    rels = spec.get("relationships", [])
    used = sorted({r.get("type", "") for r in rels})
    min_text = len(ents) + (1 if spec.get("title") else 0) + len(used)
    tc = fc.svg_text_count(svg) if exists(svg) else -1
    checks.append(check("SVG has editable <text> for every label", tc >= min_text,
                        required=f">= {min_text}", measured=tc))

    req_dpi = int(spec.get("export", {}).get("dpi", 300))
    info = fc.png_info(png) if exists(png) else None
    if info:
        checks.append(check("PNG DPI >= requested", info[2] is not None and info[2] >= req_dpi,
                            required=req_dpi, measured=info[2]))
    else:
        checks.append(check("PNG DPI >= requested", False, required=req_dpi, measured="unreadable"))
    png_i = fc.png_integrity(png) if exists(png) else {"ok": False, "reason": "missing"}
    checks.append(check("PNG structurally complete (IEND)", png_i["ok"], required=True,
                        measured=png_i["reason"]))
    pdf_i = fc.pdf_integrity(pdf) if exists(pdf) else {"ok": False, "reason": "missing"}
    checks.append(check("PDF structurally complete (%%EOF)", pdf_i["ok"], required=True,
                        measured=pdf_i["reason"]))

    if exists(prov):
        p = json.load(open(prov, encoding="utf-8"))
        pe, pr = len(p.get("entities", [])), len(p.get("relationships", []))
        missing = [e["id"] for e in p.get("entities", [])
                   if str(e.get("source", "")).strip().upper() == "UNSPECIFIED"]
        checks.append(check("provenance covers all entities & relationships",
                            pe == len(ents) and pr == len(rels),
                            required=f"{len(ents)}/{len(rels)}", measured=f"{pe}/{pr}"))
        checks.append(check("no UNSPECIFIED entity source", len(missing) == 0,
                            required=0, measured=len(missing)))
    else:
        checks.append(check("provenance covers all entities & relationships", False))
        checks.append(check("no UNSPECIFIED entity source", False))
    return checks


def validate_abstract(spec, outdir):
    checks = []
    for name in ["figure.svg", "figure.png", "figure.pdf", "provenance.json"]:
        p = os.path.join(outdir, name)
        checks.append(check(f"{name} exists", exists(p)))
    svg = os.path.join(outdir, "figure.svg")
    png = os.path.join(outdir, "figure.png")
    pdf = os.path.join(outdir, "figure.pdf")
    prov = os.path.join(outdir, "provenance.json")
    panels = spec.get("panels", [])
    min_text = len(panels) * 2 + (1 if spec.get("title") else 0)
    tc = fc.svg_text_count(svg) if exists(svg) else -1
    checks.append(check("SVG has editable <text> for panels", tc >= min_text,
                        required=f">= {min_text}", measured=tc))

    # Four elements: problem -> method -> result -> conclusion must all appear.
    absent = missing_roles(panels)
    checks.append(check("four elements present (problem/method/result/conclusion)",
                        not absent, required="4 roles",
                        measured="missing: " + ",".join(absent) if absent else "all present"))

    req_dpi = int(spec.get("export", {}).get("dpi", 300))
    info = fc.png_info(png) if exists(png) else None
    checks.append(check("PNG DPI >= requested",
                        info is not None and info[2] is not None and info[2] >= req_dpi,
                        required=req_dpi,
                        measured=info[2] if info else "unreadable"))

    png_i = fc.png_integrity(png) if exists(png) else {"ok": False, "reason": "missing"}
    checks.append(check("PNG structurally complete (IEND)", png_i["ok"], required=True,
                        measured=png_i["reason"]))
    pdf_i = fc.pdf_integrity(pdf) if exists(pdf) else {"ok": False, "reason": "missing"}
    checks.append(check("PDF structurally complete (%%EOF)", pdf_i["ok"], required=True,
                        measured=pdf_i["reason"]))

    # Truncation must be recorded in provenance, never silent.
    if exists(prov):
        try:
            pv = json.load(open(prov, encoding="utf-8"))
            recorded = {p.get("id"): bool(p.get("truncated")) for p in pv.get("panels", [])}
            expected = {p.get("id") for p in panels if len(p.get("points", [])) > 4}
            missing = sorted(str(i) for i in expected if not recorded.get(i))
            checks.append(check("points>4 truncation recorded in provenance",
                                not missing, required="all truncated panels logged",
                                measured="missing: " + ",".join(missing) if missing else "ok"))
        except Exception as e:  # noqa: BLE001
            checks.append(check("points>4 truncation recorded in provenance", False,
                                measured=f"unreadable provenance: {e}"))
    else:
        checks.append(check("points>4 truncation recorded in provenance", False,
                            measured="provenance missing"))
    return checks


def validate_pptx(spec, outdir):
    checks = []
    pptx = os.path.join(outdir, "presentation.pptx")
    ev = os.path.join(outdir, "evidence.json")
    for name, p in [("presentation.pptx", pptx), ("evidence.json", ev)]:
        checks.append(check(f"{name} exists", exists(p)))
    actual_slides = None
    if exists(pptx):
        try:
            from pptx import Presentation
            actual_slides = len(Presentation(pptx).slides)
            texts = fc.pptx_texts(pptx)
            checks.append(check("pptx opens and contains slide text", len(texts) > 0,
                                measured=f"{len(texts)} text blocks"))
        except Exception as e:
            checks.append(check("pptx opens and contains slide text", False, measured=str(e)[:120]))
    else:
        checks.append(check("pptx opens and contains slide text", False))
    if exists(ev):
        e = json.load(open(ev, encoding="utf-8"))
        expected = (len(spec.get("slides", [])) + 1 +
                    int(e.get("existing_template_slides", 0) or 0))
        checks.append(check("evidence slide count matches spec",
                            e.get("n_slides") == expected and actual_slides == expected,
                            required=expected,
                            measured={"evidence": e.get("n_slides"),
                                      "pptx": actual_slides}))
        missing = [s for s in e.get("slides", [])
                   if str(s.get("source", "")).strip().upper() == "UNSPECIFIED"]
        checks.append(check("no UNSPECIFIED slide source", len(missing) == 0,
                            required=0, measured=len(missing)))
    else:
        checks.append(check("evidence slide count matches spec", False))
        checks.append(check("no UNSPECIFIED slide source", False))
    return checks


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("outdir")
    ap.add_argument("--kind", default="figure", choices=["figure", "chart", "abstract", "pptx"])
    ap.add_argument("--preflight", default="preflight.json")
    a = ap.parse_args(argv)

    with open(a.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    if a.kind in ("figure", "chart"):
        checks = validate_figure(spec, a.outdir)
    elif a.kind == "abstract":
        checks = validate_abstract(spec, a.outdir)
    else:
        checks = validate_pptx(spec, a.outdir)

    report = {"case_id": spec.get("case_id"), "kind": a.kind,
              "all_pass": all(c["pass"] for c in checks), "checks": checks}
    with open(a.preflight, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
