#!/usr/bin/env python3
"""run_pipeline.py — CH04 单入口：verify → render → validate → assemble。

原先 SKILL.md 要求调用方按顺序手工执行四个脚本，任何一步路径或参数写错都会
留下半套产物。本脚本把四步串成一个可复跑调用：每一步的真实返回码与耗时都记录在
`pipeline_report.json`，任一步抛异常就写 `failure.json`，能组装时仍会写出
`result.json`（`status` 由 preflight 决定，不由本脚本乐观决定）。

用法：
    python run_pipeline.py --spec /app/work/spec.json --out /app/output \
        [--material /app/work/source_material.txt] \
        [--contract /input/case.json] \
        [--mplrc /app/work/mplrc] \
        [--strict-numbers] [--kind figure]

`--material` 缺省时依次尝试：`spec["source_material_path"]`、`spec["source_text"]`、
`<spec 所在目录>/source_material.txt`。

退出码：0 全链完成（preflight 全过且来源全锚定）；1 部分完成（有步骤失败，但已写出
result.json）；2 输入非法（spec 缺失/坏 JSON）。
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import assemble_result  # noqa: E402
import render_schematic  # noqa: E402
import validate_outputs  # noqa: E402
import verify_sources  # noqa: E402


def load_json(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def resolve_material(spec, spec_path, explicit):
    if explicit:
        return explicit
    for key in ("source_material_path",):
        val = spec.get(key)
        if val and os.path.isfile(val):
            return val
    side = os.path.join(os.path.dirname(os.path.abspath(spec_path)), "source_material.txt")
    if os.path.isfile(side):
        return side
    return None


def read_material(path):
    if not path or not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8-sig") as fh:
        return fh.read()


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--material", default=None)
    ap.add_argument("--contract", default=None)
    ap.add_argument("--mplrc", default=None)
    ap.add_argument("--kind", default="figure", choices=["figure", "chart"])
    ap.add_argument("--strict-numbers", action="store_true")
    a = ap.parse_args(argv)

    if not os.path.isfile(a.spec):
        print(f"[run_pipeline] ERROR: spec not found: {a.spec}", file=sys.stderr)
        return 2
    try:
        spec = load_json(a.spec)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(f"[run_pipeline] ERROR: bad spec JSON: {exc}", file=sys.stderr)
        return 2

    os.makedirs(a.out, exist_ok=True)
    if a.mplrc and os.path.isdir(a.mplrc):
        os.environ["MPLCONFIGDIR"] = os.path.abspath(a.mplrc)

    contract = load_json(a.contract) if (a.contract and os.path.isfile(a.contract)) else None
    material_path = resolve_material(spec, a.spec, a.material)
    material = read_material(material_path)

    steps = []

    def record(name, rc, detail, seconds):
        steps.append({"step": name, "rc": rc, "detail": detail,
                      "seconds": round(seconds, 3)})

    # 1. verify_sources —— 来源锚定（内部写 source_check.json）
    t0 = time.time()
    if not material.strip():
        # 共享模块 verify_sources 在空材料上会真空通过（all_anchored=True），
        # 这里必须拦住：没有材料就没有可核验的来源，不能报 complete。
        n_items = len(spec.get("entities", [])) + len(spec.get("relationships", []))
        report = {
            "case_id": spec.get("case_id"),
            "all_anchored": False,
            "numbers_all_anchored": False,
            "n_problems": n_items,
            "problems": [f"material text is empty ({n_items} sources unverifiable)"],
        }
        with open(os.path.join(a.out, "source_check.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        record("verify_sources", 1, "material empty: 0 chars, all sources unverifiable",
               time.time() - t0)
        _write_failure(a.out, "verify_sources", ValueError("material text is empty"))
    else:
        try:
            report = verify_sources.check(spec, material, a.out, a.strict_numbers)
            anchored = bool(report.get("all_anchored"))
            numbers_ok = bool(report.get("numbers_all_anchored", True)) or not a.strict_numbers
            rc = 0 if (anchored and numbers_ok) else 1
            record("verify_sources", rc,
                   f"all_anchored={anchored} n_problems={report.get('n_problems')}",
                   time.time() - t0)
        except Exception as exc:  # noqa: BLE001
            record("verify_sources", 2, f"{type(exc).__name__}: {exc}", time.time() - t0)
            _write_failure(a.out, "verify_sources", exc)

    # 2. render_schematic —— 渲染 SVG/PNG/PDF + provenance
    t0 = time.time()
    try:
        arts = render_schematic.render(spec, a.out)
        record("render_schematic", 0,
               "svg/png/pdf = {} B / {} B / {} B".format(
                   _size(arts.get("svg")), _size(arts.get("png")), _size(arts.get("pdf"))),
               time.time() - t0)
    except Exception as exc:  # noqa: BLE001
        record("render_schematic", 2, f"{type(exc).__name__}: {exc}", time.time() - t0)
        _write_failure(a.out, "render_schematic", exc)

    # 3. validate_outputs —— 机械 preflight，读实际文件
    t0 = time.time()
    preflight_path = os.path.join(a.out, "preflight.json")
    try:
        checks = (validate_outputs.validate_figure(spec, a.out) if a.kind == "figure"
                  else validate_outputs.validate_abstract(spec, a.out))
        preflight = {"case_id": spec.get("case_id"), "kind": a.kind,
                     "all_pass": all(c["pass"] for c in checks), "checks": checks}
        with open(preflight_path, "w", encoding="utf-8") as fh:
            json.dump(preflight, fh, ensure_ascii=False, indent=2)
        failed = [c["name"] for c in checks if not c["pass"]]
        record("validate_outputs", 0 if preflight["all_pass"] else 1,
               f"all_pass={preflight['all_pass']}"
               + (f" failed={failed}" if failed else ""),
               time.time() - t0)
    except Exception as exc:  # noqa: BLE001
        record("validate_outputs", 2, f"{type(exc).__name__}: {exc}", time.time() - t0)
        _write_failure(a.out, "validate_outputs", exc)

    # 4. assemble_result —— 由 preflight 决定 status，透传契约
    t0 = time.time()
    try:
        result = assemble_result.build(spec, a.out, contract)
        with open(os.path.join(a.out, "result.json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2)
        record("assemble_result", 0, f"status={result.get('status')}", time.time() - t0)
    except Exception as exc:  # noqa: BLE001
        record("assemble_result", 2, f"{type(exc).__name__}: {exc}", time.time() - t0)
        _write_failure(a.out, "assemble_result", exc)

    summary = {
        "case_id": spec.get("case_id"),
        "material_path": material_path,
        "material_chars": len(material),
        "contract_path": a.contract if contract else None,
        "steps": steps,
        "all_steps_ok": all(s["rc"] == 0 for s in steps),
    }
    with open(os.path.join(a.out, "pipeline_report.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["all_steps_ok"] else 1


def _size(path):
    if not path:
        return "-"
    try:
        return os.path.getsize(path)
    except OSError:
        return "?"


def _write_failure(outdir, step, exc):
    payload = {"step": step, "error": f"{type(exc).__name__}: {exc}",
               "traceback": traceback.format_exc(limit=6)}
    try:
        with open(os.path.join(outdir, "failure.json"), "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
    except OSError:
        pass


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
