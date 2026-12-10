#!/usr/bin/env python3
"""Shared CH06/CH08 V4 deck pipeline with visual and narrative evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

import build_deck_v4
import deck_checks
import result_contract
import science_ir
import validate_outputs

REQUIRED = ["presentation.pptx", "evidence.json", "slides_text.txt", "visual_audit.json",
            "page_map.json", "speaker_notes.md", "render.json", "manifest.json"]


def dump(path, value):
    with open(path, "w", encoding="utf-8") as fh:
        if isinstance(value, str):
            fh.write(value)
        else:
            json.dump(value, fh, ensure_ascii=False, indent=2)


def file_sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("spec")
    parser.add_argument("material")
    parser.add_argument("outdir")
    parser.add_argument("--contract")
    parser.add_argument("--profile", choices=["paper", "report"], required=True)
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args(argv)
    spec = science_ir.load_json(args.spec)
    contract = science_ir.load_json(args.contract) if args.contract else None
    with open(args.material, encoding="utf-8-sig") as fh:
        material = fh.read()
    os.makedirs(args.outdir, exist_ok=True)
    source = deck_checks.audit(spec, material, args.strict_numbers, args.profile)
    science_ir.write_report(source, args.outdir)
    visual = None
    build_error = None
    if source["ok"]:
        try:
            build_deck_v4.build(spec, args.spec, args.outdir)
            visual = science_ir.load_json(os.path.join(args.outdir, "visual_audit.json"))
            page_map = [{"slide_index": index + 2, "claim": slide.get("title"),
                         "evidence_strength": slide.get("evidence_strength"),
                         "source": slide.get("source"),
                         "qa_count": str(slide.get("notes", "")).count("问答"),
                         "notes_markers": [marker for marker in ("主张", "证据", "问答")
                                           if marker in str(slide.get("notes", ""))]}
                        for index, slide in enumerate(spec["slides"])]
            dump(os.path.join(args.outdir, "page_map.json"), page_map)
            notes = []
            for index, slide in enumerate(spec["slides"], 2):
                notes.extend([f"## Slide {index}: {slide.get('title', '')}", slide.get("notes", ""), ""])
            dump(os.path.join(args.outdir, "speaker_notes.md"), "\n".join(notes))
            dump(os.path.join(args.outdir, "render.json"),
                 {"renderer_available": False, "pdf": None, "previews": [],
                  "note": "Runtime renderer not invoked by this deterministic builder."})
            validate_outputs.main([args.spec, args.outdir, "--kind", "pptx",
                                   "--preflight", os.path.join(args.outdir, "preflight.json")])
            preflight = science_ir.load_json(os.path.join(args.outdir, "preflight.json"))
        except (OSError, ValueError) as exc:
            build_error = str(exc)
            preflight = {"case_id": spec.get("case_id"), "kind": "pptx", "checks": []}
    else:
        preflight = {"case_id": spec.get("case_id"), "kind": "pptx", "checks": []}
    preflight["checks"].extend([
        {"name": "slide evidence, narrative and time budget", "pass": source["ok"],
         "measured": source["n_problems"]},
        {"name": "native deck build completed", "pass": build_error is None and visual is not None,
         "measured": build_error},
        {"name": "embedded visuals byte-identical and aspect-preserved",
         "pass": bool(visual and visual["all_pass"]),
         "measured": None if visual is None else visual["n_visuals"]},
    ])
    preflight["all_pass"] = all(check.get("pass") for check in preflight["checks"])
    dump(os.path.join(args.outdir, "preflight.json"), preflight)
    manifest_files = {}
    for name in REQUIRED[:-1]:
        path = os.path.join(args.outdir, name)
        if os.path.isfile(path):
            manifest_files[name] = {"bytes": os.path.getsize(path), "sha256": file_sha(path)}
    dump(os.path.join(args.outdir, "manifest.json"),
         {"case_id": spec.get("case_id"), "files": manifest_files})
    result = result_contract.assemble(spec, args.outdir, contract, preflight, REQUIRED)
    result["deck_verification"] = {"source_ok": source["ok"],
                                   "named": source.get("deck_checks", []),
                                   "visual_all_pass": bool(visual and visual["all_pass"])}
    dump(os.path.join(args.outdir, "result.json"), result)
    print(json.dumps({"status": result["status"], "source_ok": source["ok"],
                      "visual_all_pass": bool(visual and visual["all_pass"]),
                      "limits": result.get("limits")}, ensure_ascii=False))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[run_deck_v4] invalid input: {exc}", file=sys.stderr)
        sys.exit(2)
