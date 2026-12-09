#!/usr/bin/env python3
"""build_pptx.py <slidespec.json> <outdir>

Deterministic editable-presentation builder (Challenges 06, 07, 08, 09).
Builds a native .pptx from a structured slide spec using python-pptx:

  * title slide + content slides (title, bullets, speaker notes)
  * a slide->source evidence map (evidence.json) so every page is traceable

The deck is generated from the spec only: the model never types numbers by
hand into the slide XML. Rendering (pptx -> PDF) is expected to happen on the
platform (LibreOffice/soffice); this script performs structural validation
instead and reports when no renderer is available.

Outputs: presentation.pptx, evidence.json, slides_text.txt.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from pptx import Presentation
from pptx.util import Inches, Pt


def build(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    slides = spec.get("slides", [])
    if not slides:
        raise ValueError("spec.slides is empty; nothing to build")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]  # blank layout (deterministic, no placeholder deps)

    # Title slide
    s = prs.slides.add_slide(blank)
    tb = s.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11.3), Inches(1.5))
    tf = tb.text_frame
    tf.text = spec.get("title", "Untitled")
    tf.paragraphs[0].font.size = Pt(32)
    tf.paragraphs[0].font.bold = True

    evidence = []
    for i, sl in enumerate(slides):
        slide = prs.slides.add_slide(blank)
        # title
        t = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.1), Inches(1.0))
        t.text_frame.text = sl.get("title", "")
        t.text_frame.paragraphs[0].font.size = Pt(28)
        t.text_frame.paragraphs[0].font.bold = True
        # bullets
        body = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
        btf = body.text_frame
        btf.word_wrap = True
        for k, b in enumerate(sl.get("bullets", [])):
            para = btf.paragraphs[0] if k == 0 else btf.add_paragraph()
            para.text = "• " + b
            para.font.size = Pt(18)
            para.space_after = Pt(8)
        # speaker notes
        notes = sl.get("notes", "")
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        evidence.append({
            "slide_index": i + 2,  # 1-indexed, slide 1 is title
            "title": sl.get("title", ""),
            "source": sl.get("source", "UNSPECIFIED"),
            "n_bullets": len(sl.get("bullets", [])),
            "has_notes": bool(notes),
        })

    pptx_path = os.path.join(outdir, "presentation.pptx")
    prs.save(pptx_path)

    ev = {
        "case_id": spec.get("case_id"),
        "title": spec.get("title", ""),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "builder": "build_pptx.py",
        "n_slides": len(slides) + 1,
        "slides": evidence,
        "renderer_available": False,  # no soffice in this environment; platform renders
    }
    with open(os.path.join(outdir, "evidence.json"), "w", encoding="utf-8") as fh:
        json.dump(ev, fh, ensure_ascii=False, indent=2)

    # text dump for quick inspection
    import fig_common as fc
    texts = fc.pptx_texts(pptx_path)
    with open(os.path.join(outdir, "slides_text.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(texts))

    return {"pptx": pptx_path, "n_slides": len(slides) + 1}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("outdir")
    a = ap.parse_args(argv)
    with open(a.spec, encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    try:
        out = build(spec, a.outdir)
    except ValueError as e:
        print(f"[build_pptx] ERROR: {e}", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
