#!/usr/bin/env python3
"""V4 native PPTX builder with source-bound visual embedding and verification."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

from pptx import Presentation
from pptx.util import Pt

import slide_visuals


def build(spec, spec_path, outdir):
    slides = spec.get("slides", [])
    if not slides:
        raise ValueError("spec.slides is empty")
    os.makedirs(outdir, exist_ok=True)
    prs = Presentation()
    cover = prs.slides.add_slide(prs.slide_layouts[0])
    cover.shapes.title.text = spec.get("title", "Untitled")
    cover.shapes.title.text_frame.paragraphs[0].font.size = Pt(30)
    if len(cover.placeholders) > 1:
        brief = spec.get("brief", {})
        subtitle = " | ".join(str(value) for value in
                              [brief.get("audience") or spec.get("audience"),
                               brief.get("duration_minutes") or spec.get("duration_min")] if value)
        cover.placeholders[1].text = subtitle

    plans = []
    evidence = []
    base_dir = os.path.dirname(os.path.abspath(spec_path))
    for index, slide_spec in enumerate(slides, 2):
        visual = slide_visuals.resolve_visual(slide_spec, base_dir)
        layout = prs.slide_layouts[4] if visual else prs.slide_layouts[1]
        slide = prs.slides.add_slide(layout)
        slide.shapes.title.text = slide_spec.get("title", "")
        slide.shapes.title.text_frame.paragraphs[0].font.size = Pt(26)
        slide.shapes.title.text_frame.paragraphs[0].font.bold = True
        # Two-content layout: idx2/4 are the actual left/right body regions;
        # idx1/3 are small column-heading placeholders, not bullet bodies.
        body = slide.placeholders[2] if visual else slide.placeholders[1]
        text_frame = body.text_frame
        text_frame.word_wrap = True
        for bullet_index, bullet in enumerate(slide_spec.get("bullets", [])):
            paragraph = text_frame.paragraphs[0] if bullet_index == 0 else text_frame.add_paragraph()
            # Native body placeholders already carry bullet formatting.
            paragraph.text = str(bullet)
            paragraph.font.size = Pt(18 if visual else 20)
            paragraph.space_after = Pt(8)
        notes = slide_spec.get("notes", "")
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        record = {"slide_index": index, "title": slide_spec.get("title", ""),
                  "source": slide_spec.get("source", "UNSPECIFIED"),
                  "n_bullets": len(slide_spec.get("bullets", [])),
                  "has_notes": bool(notes),
                  "evidence_strength": slide_spec.get("evidence_strength"),
                  "role": slide_spec.get("role")}
        if visual:
            placeholder = slide.placeholders[4]
            plan = slide_visuals.insert_visual(slide, placeholder, visual, index, outdir)
            record["visual"] = plan
            plans.append({"slide_index": index, "plan": plan})
        evidence.append(record)

    output_path = os.path.join(outdir, "presentation.pptx")
    prs.save(output_path)
    # Inspect the saved package, not the in-memory deck.
    reopened = Presentation(output_path)
    visual_results = []
    for item in plans:
        result = slide_visuals.inspect_visual(reopened.slides[item["slide_index"] - 1], item["plan"])
        result["slide_index"] = item["slide_index"]
        visual_results.append(result)
    by_index = {item["slide_index"]: item for item in visual_results}
    for record in evidence:
        if "visual" in record:
            record["visual"]["inspection"] = by_index[record["slide_index"]]
    payload = {"case_id": spec.get("case_id"), "title": spec.get("title", ""),
               "generated_at": datetime.now(timezone.utc).isoformat(),
               "builder": "build_deck_v4.py", "n_slides": len(slides) + 1,
               "slides": evidence, "renderer_available": False}
    with open(os.path.join(outdir, "evidence.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    visual_audit = {"all_pass": all(item["pass"] for item in visual_results),
                    "n_visuals": len(visual_results), "visuals": visual_results}
    with open(os.path.join(outdir, "visual_audit.json"), "w", encoding="utf-8") as fh:
        json.dump(visual_audit, fh, ensure_ascii=False, indent=2)
    import fig_common as fc
    with open(os.path.join(outdir, "slides_text.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(fc.pptx_texts(output_path)))
    return {"pptx": output_path, "n_slides": len(slides) + 1,
            "n_visuals": len(visual_results), "visual_all_pass": visual_audit["all_pass"]}
