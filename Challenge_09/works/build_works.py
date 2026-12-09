#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_works.py — 重新生成 Challenge_09/works 下的全部案例产物（真实运行）。

对每个案例依次执行（与 SKILL.md 的 Workflow 一一对应）：

  1. scripts/inspect_template.py   -> template_info.json
  2. scripts/verify_sources.py     -> source_check.json
  3. scripts/apply_template.py     -> presentation.pptx / evidence.json /
                                      slides_text.txt / template_inheritance.json
  4. scripts/validate_outputs.py   -> preflight.json（--kind pptx）
  5. scripts/assemble_result.py    -> result.json
  6. scripts/apply_template.py --finalize -> 把继承摘要并入 result.json

用法：
  python works/build_works.py [--only case_id]

会覆盖 works/<case>/ 下的产物；works/_fixtures/template.pptx 由
tests/fixtures/make_template.py 生成。日志写入 works/build_log.txt。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skill", "scripts")
WORKS = os.path.join(ROOT, "works")
FIXTURES = os.path.join(WORKS, "_fixtures")
TESTS_FIX = os.path.join(ROOT, "tests", "fixtures")

TEMPLATE = os.path.join(FIXTURES, "template.pptx")

CASES = [
    {"id": "case_alphafold3", "expect_verify": 0, "expect_validate": 0,
     "expect_status": "complete"},
    {"id": "case_compact", "expect_verify": 0, "expect_validate": 0,
     "expect_status": "complete"},
    {"id": "case_longtitle", "expect_verify": 0, "expect_validate": 0,
     "expect_status": "complete"},
    {"id": "case_bad_source", "expect_verify": 1, "expect_validate": 1,
     "expect_status": "partial"},
]

ENV = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")


def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=ENV)
    return p.returncode, p.stdout, p.stderr


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    a = ap.parse_args(argv)
    os.makedirs(FIXTURES, exist_ok=True)

    lines = [f"build_works.py run at {datetime.now(timezone.utc).isoformat()}"]

    rc, so, se = run([os.path.join(TESTS_FIX, "make_template.py"), TEMPLATE])
    lines.append(f"[template] make_template rc={rc} {se.strip()[:120]}")
    if rc != 0:
        print("\n".join(lines)); return 1

    rc, so, se = run([os.path.join(SKILL, "inspect_template.py"), TEMPLATE, FIXTURES])
    lines.append(f"[template] inspect_template rc={rc} -> _fixtures/template_info.json")
    if rc != 0:
        print("\n".join(lines)); return 1

    ok = True
    for case in CASES:
        if a.only and a.only != case["id"]:
            continue
        cdir = os.path.join(WORKS, case["id"])
        spec = os.path.join(cdir, "slidespec.json")
        material = os.path.join(cdir, "source_material.txt")
        lines.append("")
        lines.append(f"=== {case['id']} ===")

        rc, so, se = run([os.path.join(SKILL, "inspect_template.py"), TEMPLATE, cdir])
        lines.append(f"  inspect_template rc={rc}")
        ok = ok and rc == 0

        rc, so, se = run([os.path.join(SKILL, "verify_sources.py"), spec, material, cdir])
        anchored = None
        p = os.path.join(cdir, "source_check.json")
        if os.path.isfile(p):
            anchored = json.load(open(p, encoding="utf-8")).get("all_anchored")
        lines.append(f"  verify_sources rc={rc} (expect {case['expect_verify']}) all_anchored={anchored}")
        ok = ok and rc == case["expect_verify"]

        rc, so, se = run([os.path.join(SKILL, "apply_template.py"), spec, cdir])
        inh = None
        ip = os.path.join(cdir, "template_inheritance.json")
        if os.path.isfile(ip):
            d = json.load(open(ip, encoding="utf-8"))
            inh = {"all_pass": d.get("all_pass"), "n_slides": d.get("n_slides"),
                   "layouts_used": d.get("layouts_used")}
        lines.append(f"  apply_template rc={rc} inheritance={inh} {se.strip()[:160]}")
        ok = ok and rc == 0

        pf = os.path.join(cdir, "preflight.json")
        rc, so, se = run([os.path.join(SKILL, "validate_outputs.py"), spec, cdir,
                          "--kind", "pptx", "--preflight", pf])
        lines.append(f"  validate_outputs rc={rc} (expect {case['expect_validate']})")
        ok = ok and rc == case["expect_validate"]

        rc, so, se = run([os.path.join(SKILL, "assemble_result.py"), spec, cdir])
        status = None
        rp = os.path.join(cdir, "result.json")
        if os.path.isfile(rp):
            status = json.load(open(rp, encoding="utf-8")).get("status")
        lines.append(f"  assemble_result rc={rc} status={status}")
        ok = ok and rc == 0

        rc, so, se = run([os.path.join(SKILL, "apply_template.py"), "--finalize", cdir])
        lines.append(f"  finalize rc={rc}")
        if os.path.isfile(rp):
            status = json.load(open(rp, encoding="utf-8")).get("status")
        lines.append(f"  final status={status} (expect {case['expect_status']})")
        ok = ok and status == case["expect_status"]

        sizes = {}
        for f in sorted(os.listdir(cdir)):
            fp = os.path.join(cdir, f)
            if os.path.isfile(fp):
                sizes[f] = os.path.getsize(fp)
        lines.append("  files: " + json.dumps(sizes, ensure_ascii=False))

    lines.append("")
    lines.append(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    out = "\n".join(lines) + "\n"
    with open(os.path.join(WORKS, "build_log.txt"), "w", encoding="utf-8") as fh:
        fh.write(out)
    print(out)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
