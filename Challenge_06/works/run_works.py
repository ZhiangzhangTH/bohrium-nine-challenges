#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_works.py — V3 works generator for Challenge 06 (paper -> academic PPT).

For every case under works/:
  1. read input/case.json, input/paper_source.json, input/slidespec.json
  2. build a synthetic paper PDF with PyMuPDF (no real publication is used)
  3. run the REAL chain: extract_pdf -> paper.json -> source_material.txt
     -> verify_sources -> build_pptx -> validate_outputs --kind pptx
     -> assemble_result -> result.json
  4. check that every slide `source` page prefix resolves to the page that
     actually contains that line in the extracted paper.json
  5. write output/render_note.json with renderer_available=false (no
     office-renderer / soffice in this environment) and a per-case run.log

Nothing is copied from V2: PDFs, specs, decks and reports are regenerated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SCRIPTS = os.path.join(CH, "skill", "scripts")
PY = sys.executable

CASES = [
    # name, expected verify/build/validate/assemble exits, expected status
    ("case_photocat", (0, 0, 0, 0), "complete"),
    ("case_cathode", (0, 0, 0, 0), "complete"),
    ("case_mycorrhiza", (0, 0, 0, 0), "complete"),
    ("case_negative", (1, 0, 1, 0), "partial"),
]

SOURCE_RE = re.compile(r"^\[Page (\d+)\]\s+(.*)$")


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def make_pdf(paper_source, out_pdf):
    """Write one title + N body lines per page using PyMuPDF (ASCII text)."""
    import fitz

    doc = fitz.open()
    for pg in paper_source["pages"]:
        page = doc.new_page(width=595, height=842)
        page.insert_text((56, 70), pg["title"], fontsize=15, fontname="helv")
        y = 112
        for line in pg["lines"]:
            if len(line) > 88:
                raise ValueError(
                    f"paper line too long for one PDF line ({len(line)} chars): {line!r}")
            page.insert_text((56, y), line, fontsize=10.5, fontname="helv")
            y += 24
    doc.save(out_pdf)
    doc.close()
    return len(paper_source["pages"])


def material_from_paper(paper_json):
    """Build source_material.txt from the EXTRACTED paper.json."""
    lines = []
    for page in paper_json["pages"]:
        n = page["page"]
        for raw in str(page.get("text", "")).split("\n"):
            ln = raw.rstrip()
            if ln.strip():
                lines.append(f"[Page {n}] {ln.strip()}")
    return "\n".join(lines) + "\n"


def page_index(paper_json):
    idx = {}
    for page in paper_json["pages"]:
        n = page["page"]
        for raw in str(page.get("text", "")).split("\n"):
            ln = raw.strip()
            if ln:
                idx.setdefault(ln, []).append(n)
    return idx


def norm(s):
    return re.sub(r"\s+", "", s or "")


def locator_report(spec, paper_json):
    idx = page_index(paper_json)
    n_pages = paper_json["n_pages"]
    rows = []
    for i, sl in enumerate(spec.get("slides", [])):
        src = str(sl.get("source", ""))
        m = SOURCE_RE.match(src)
        page_ok = bool(m)
        declared = int(m.group(1)) if m else None
        line = m.group(2).strip() if m else ""
        actual = idx.get(line)
        resolved = bool(actual) and declared in actual
        has_fig = bool(re.search(r"\b(Fig\.?|Table)\s*\d", src, re.I))
        rows.append({
            "slide": i + 2,
            "declared_page": declared,
            "page_range_ok": declared is not None and 1 <= declared <= n_pages,
            "line_found_on_pages": actual,
            "page_matches_line": resolved,
            "has_fig_or_table": has_fig,
        })
    return rows


def run(script, args, cwd):
    p = subprocess.run([PY, os.path.join(SCRIPTS, script)] + args,
                       cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, p.stdout, p.stderr


def summarize_json(text):
    try:
        obj = json.loads(text)
    except Exception:
        return {}
    keep = {}
    for k in ("case_id", "status", "all_pass", "all_anchored", "n_problems",
              "n_checked", "n_slides", "counts", "limits"):
        if k in obj:
            keep[k] = obj[k]
    if "checks" in obj:
        keep["failing_checks"] = [c["name"] for c in obj["checks"] if not c["pass"]]
    return keep


def do_case(name, expects, expected_status, log):
    cdir = os.path.join(HERE, name)
    indir = os.path.join(cdir, "input")
    outdir = os.path.join(cdir, "output")
    shutil.rmtree(outdir, ignore_errors=True)
    os.makedirs(outdir, exist_ok=True)

    case = load(os.path.join(indir, "case.json"))
    paper_source = load(os.path.join(indir, "paper_source.json"))
    spec_path = os.path.join(indir, "slidespec.json")
    spec = load(spec_path)

    pdf = os.path.join(indir, "paper.pdf")
    n_pages = make_pdf(paper_source, pdf)
    log.append(f"### {name}")
    log.append(f"  synthetic PDF      : {pdf} ({n_pages} pages, {os.path.getsize(pdf)} B)")
    log.append(f"  spec               : {len(spec['slides'])} content slides, case_id={spec['case_id']}")

    rc, so, se = run("extract_pdf.py", [pdf, indir], HERE)
    log.append(f"  extract_pdf rc     : {rc} (expect 0)  stderr={se.strip()[:100]}")
    paper_json = load(os.path.join(indir, "paper.json"))
    material = material_from_paper(paper_json)
    with open(os.path.join(indir, "source_material.txt"), "w", encoding="utf-8") as fh:
        fh.write(material)
    n_material_lines = len(material.splitlines())
    log.append(f"  paper.json         : n_pages={paper_json['n_pages']}, "
               f"source_material lines={n_material_lines}")

    loc = locator_report(spec, paper_json)
    bad_page = [r for r in loc if not r["page_matches_line"]]
    no_fig = [r for r in loc if not r["has_fig_or_table"]]
    log.append("  locator            : " +
               ", ".join(f"slide {r['slide']}->p{r['declared_page']}"
                         f"{'OK' if r['page_matches_line'] else 'MISMATCH'}" for r in loc))

    verify_out = os.path.join(indir, "source_check.json")
    rc_v, so_v, se_v = run("verify_sources.py", [spec_path, os.path.join(indir, "source_material.txt"), indir], HERE)
    rc_b, so_b, se_b = run("build_pptx.py", [spec_path, outdir], HERE)
    rc_l, so_l, se_l = run("validate_outputs.py",
                           [spec_path, outdir, "--kind", "pptx",
                            "--preflight", os.path.join(outdir, "preflight.json")], HERE)
    if os.path.isfile(verify_out):
        shutil.copyfile(verify_out, os.path.join(outdir, "source_check.json"))
    rc_a, so_a, se_a = run("assemble_result.py", [spec_path, outdir], HERE)

    exits = (rc_v, rc_b, rc_l, rc_a)
    status = load(os.path.join(outdir, "result.json"))["status"] if os.path.isfile(
        os.path.join(outdir, "result.json")) else None

    render_note = {
        "renderer_available": False,
        "renderer_tool": None,
        "reason": ("no office-renderer / pdf-render-tool / soffice in this local "
                   "environment; preview was NOT generated"),
        "preview_source": "none; only validate_outputs --kind pptx structural preflight",
        "template_adapted": False,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    dump(os.path.join(outdir, "render_note.json"), render_note)

    log.append(f"  verify_sources rc  : {rc_v} (expect {expects[0]})")
    log.append(f"  build_pptx rc      : {rc_b} (expect {expects[1]})")
    log.append(f"  validate rc        : {rc_l} (expect {expects[2]})")
    log.append(f"  assemble rc        : {rc_a} (expect {expects[3]})  status={status}")
    if se_v.strip():
        log.append(f"  verify stderr      : {se_v.strip()[:160]}")
    if se_b.strip():
        log.append(f"  build stderr       : {se_b.strip()[:160]}")
    if se_l.strip():
        log.append(f"  validate stderr    : {se_l.strip()[:160]}")

    files = {}
    for f in ["presentation.pptx", "evidence.json", "slides_text.txt",
              "preflight.json", "source_check.json", "result.json", "render_note.json"]:
        p = os.path.join(outdir, f)
        files[f] = {"exists": os.path.isfile(p),
                    "bytes": os.path.getsize(p) if os.path.isfile(p) else 0,
                    "sha256": sha256(p) if os.path.isfile(p) else None}

    preflight = load(os.path.join(outdir, "preflight.json")) if os.path.isfile(
        os.path.join(outdir, "preflight.json")) else {}
    source_check = load(os.path.join(outdir, "source_check.json")) if os.path.isfile(
        os.path.join(outdir, "source_check.json")) else {}
    evidence = load(os.path.join(outdir, "evidence.json")) if os.path.isfile(
        os.path.join(outdir, "evidence.json")) else {}

    ok = (exits == expects and status == expected_status
          and all(v["exists"] for v in files.values()))
    if expected_status == "complete":
        ok = ok and all(r["page_matches_line"] for r in loc)
    log.append(f"  preflight failing  : {[c['name'] for c in preflight.get('checks', []) if not c['pass']]}")
    log.append(f"  source problems    : {[p.get('problem') for p in source_check.get('problems', [])]}")
    log.append(f"  evidence slides    : {[s['slide_index'] for s in evidence.get('slides', [])]}")
    log.append(f"  => {name}: {'PASS' if ok else 'FAIL'}")
    log.append("")

    return {
        "case": name,
        "case_id": spec["case_id"],
        "pass": ok,
        "exits": list(exits),
        "expected_exits": list(expects),
        "status": status,
        "expected_status": expected_status,
        "n_content_slides": len(spec["slides"]),
        "n_deck_slides": evidence.get("n_slides"),
        "extract": {"n_pages": paper_json["n_pages"], "n_material_lines": n_material_lines},
        "source_check": {k: source_check.get(k) for k in
                         ("n_checked", "n_problems", "all_anchored")},
        "source_problems": [p.get("problem") for p in source_check.get("problems", [])],
        "preflight_all_pass": preflight.get("all_pass"),
        "preflight_failing": [c["name"] for c in preflight.get("checks", []) if not c["pass"]],
        "locator": loc,
        "locator_bad_pages": [r["slide"] for r in bad_page],
        "locator_no_fig": [r["slide"] for r in no_fig],
        "render_note": render_note,
        "files": files,
    }


def main():
    log = []
    log.append("=" * 78)
    log.append("Challenge 06 works/run_works.py — V3 regeneration")
    log.append(f"time   : {datetime.now(timezone.utc).isoformat()}")
    log.append(f"root   : {HERE}")
    log.append(f"python : {sys.version.split()[0]}")
    log.append("=" * 78)
    log.append("")

    results = []
    for name, expects, expected_status in CASES:
        start = len(log)
        results.append(do_case(name, expects, expected_status, log))
        with open(os.path.join(HERE, f"{name}", "run.log"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(log[start:]) + "\n")

    n_pass = sum(r["pass"] for r in results)
    manifest = {
        "suite": "challenge-06 v3 works",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "note": ("all papers are synthetic PDFs built with PyMuPDF for pipeline "
                 "testing; they are not real publications and not official cases"),
        "n_cases": len(results),
        "n_pass": n_pass,
        "all_pass": n_pass == len(results),
        "renderer": {"renderer_available": False,
                     "reason": "no office-renderer / soffice locally"},
        "cases": results,
    }
    dump(os.path.join(HERE, "works_manifest.json"), manifest)

    log.append("=" * 78)
    log.append(f"SUMMARY {n_pass}/{len(results)} cases pass")
    for r in results:
        log.append(f"  {r['case']:<16} {'PASS' if r['pass'] else 'FAIL'}  "
                   f"exits={r['exits']} status={r['status']}")
    log.append("=" * 78)
    text = "\n".join(log) + "\n"
    with open(os.path.join(HERE, "works_run_output.txt"), "w", encoding="utf-8") as fh:
        fh.write(text)
    sys.stdout.write(text)
    return 0 if manifest["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
