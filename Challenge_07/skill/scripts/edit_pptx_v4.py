#!/usr/bin/env python3
"""Edit only requested PPTX text frames, preserving shape geometry and styles."""

from __future__ import annotations

import json
import os
from copy import deepcopy

from pptx import Presentation

import deck_diff


def text_shapes(slide):
    return [shape for shape in slide.shapes if getattr(shape, "has_text_frame", False)]


def replace_paragraphs(text_frame, texts, bullet=False):
    paragraphs = list(text_frame.paragraphs)
    ppr = deepcopy(paragraphs[0]._p.pPr) if paragraphs and paragraphs[0]._p.pPr is not None else None
    runs = paragraphs[0].runs if paragraphs else []
    rpr = deepcopy(runs[0]._r.rPr) if runs and runs[0]._r.rPr is not None else None
    text_frame.clear()
    for index, value in enumerate(texts):
        paragraph = text_frame.paragraphs[0] if index == 0 else text_frame.add_paragraph()
        if paragraph._p.pPr is not None:
            paragraph._p.remove(paragraph._p.pPr)
        if ppr is not None:
            paragraph._p.insert(0, deepcopy(ppr))
        run = paragraph.add_run()
        if run._r.rPr is not None:
            run._r.remove(run._r.rPr)
        if rpr is not None:
            run._r.insert(0, deepcopy(rpr))
        value = str(value)
        run.text = ("• " + value) if bullet and not value.startswith("• ") else value


def apply_edits(spec, spec_path, outdir):
    source_path = spec.get("input_deck")
    if not source_path:
        raise ValueError("input_deck is required for edit mode")
    if not os.path.isabs(source_path):
        source_path = os.path.join(os.path.dirname(os.path.abspath(spec_path)), source_path)
    if not os.path.isfile(source_path):
        raise ValueError(f"input deck not found: {source_path}")
    changes = spec.get("slides")
    if not isinstance(changes, list) or not changes:
        raise ValueError("edit spec requires a non-empty slides list")
    indices = [int(change.get("slide_index")) for change in changes]
    if len(indices) != len(set(indices)):
        raise ValueError("duplicate slide_index in edit spec")
    prs = Presentation(source_path)
    if any(index < 1 or index > len(prs.slides) for index in indices):
        raise ValueError("slide_index outside input deck")

    old_evidence_path = os.path.join(os.path.dirname(source_path), "evidence.json")
    old_sources = {}
    if os.path.isfile(old_evidence_path):
        with open(old_evidence_path, encoding="utf-8-sig") as fh:
            old_evidence = json.load(fh)
        old_sources = {int(item["slide_index"]): item.get("source")
                       for item in old_evidence.get("slides", [])}

    trace = []
    change_by_index = {int(change["slide_index"]): change for change in changes}
    for index in indices:
        change = change_by_index[index]
        slide = prs.slides[index - 1]
        shapes = text_shapes(slide)
        if not shapes:
            raise ValueError(f"slide {index} has no editable text frame")
        before = {"title": shapes[0].text,
                  "bullets": shapes[1].text if len(shapes) > 1 else "",
                  "notes": slide.notes_slide.notes_text_frame.text}
        if "title" in change:
            replace_paragraphs(shapes[0].text_frame, [change["title"]])
        if "bullets" in change:
            if len(shapes) < 2:
                raise ValueError(f"slide {index} has no body text frame")
            bullets = change["bullets"]
            if not isinstance(bullets, list) or not bullets:
                raise ValueError(f"slide {index} bullets must be a non-empty list")
            replace_paragraphs(shapes[1].text_frame, bullets, bullet=True)
        if "notes" in change:
            slide.notes_slide.notes_text_frame.text = str(change["notes"])
        after = {"title": shapes[0].text,
                 "bullets": shapes[1].text if len(shapes) > 1 else "",
                 "notes": slide.notes_slide.notes_text_frame.text}
        if before == after:
            raise ValueError(f"slide {index} edit is a no-op")
        trace.append({"slide_index": index, "reason": change.get("change_reason"),
                      "source": change.get("source"), "before": before, "after": after})

    os.makedirs(outdir, exist_ok=True)
    output_path = os.path.join(outdir, "presentation.pptx")
    prs.save(output_path)
    # Reopen the actual file, not the in-memory object, for all evidence.
    check_prs = Presentation(output_path)
    evidence_slides = []
    text_lines = []
    for index, slide in enumerate(check_prs.slides, 1):
        shapes = text_shapes(slide)
        title = shapes[0].text if shapes else ""
        body = shapes[1].text if len(shapes) > 1 else ""
        notes = slide.notes_slide.notes_text_frame.text
        evidence_slides.append({
            "slide_index": index, "title": title,
            "source": change_by_index.get(index, {}).get(
                "source", old_sources.get(index, "COVER" if index == 1 else "UNSPECIFIED")),
            "n_bullets": len(shapes[1].text_frame.paragraphs) if len(shapes) > 1 else 0,
            "has_notes": bool(notes.strip()), "edited": index in change_by_index})
        text_lines.extend([f"## Slide {index}: {title}", body, ""])
    evidence = {"case_id": spec.get("case_id"), "builder": "edit_pptx_v4.py",
                "input_sha256": deck_diff.sha256_file(source_path),
                "output_sha256": deck_diff.sha256_file(output_path),
                "n_slides": len(check_prs.slides), "slides": evidence_slides}
    with open(os.path.join(outdir, "evidence.json"), "w", encoding="utf-8") as fh:
        json.dump(evidence, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(outdir, "slides_text.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(text_lines))
    with open(os.path.join(outdir, "edit_trace.json"), "w", encoding="utf-8") as fh:
        json.dump({"case_id": spec.get("case_id"), "input_deck": os.path.basename(source_path),
                   "changes": trace}, fh, ensure_ascii=False, indent=2)
    fidelity = deck_diff.audit(source_path, output_path, indices)
    with open(os.path.join(outdir, "deck_fidelity.json"), "w", encoding="utf-8") as fh:
        json.dump(fidelity, fh, ensure_ascii=False, indent=2)
    return {"presentation": output_path, "n_slides": len(check_prs.slides),
            "changed_slides": indices, "fidelity_all_pass": fidelity["all_pass"]}
