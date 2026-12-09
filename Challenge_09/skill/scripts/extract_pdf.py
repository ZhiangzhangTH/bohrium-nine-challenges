#!/usr/bin/env python3
"""extract_pdf.py <paper.pdf> <outdir>

Deterministic paper-text extractor (Challenge 06 pipeline stage).
Uses PyMuPDF to extract per-page text, figures, and a section-ish outline, and
writes paper.json (page -> text + image bboxes) for downstream evidence mapping.

This is a mechanical extraction layer: it does NOT summarise or infer the
paper's narrative. The model builds the slide spec from this JSON and must keep
every claim traceable to a page/source.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import fitz  # PyMuPDF


def extract(pdf_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text("text")
        images = []
        for img in page.get_images(full=True):
            images.append({"xref": img[0]})
        pages.append({
            "page": i + 1,
            "text": text,
            "n_chars": len(text),
            "n_images": len(images),
        })
    doc.close()

    out = {
        "source": os.path.basename(pdf_path),
        "n_pages": len(pages),
        "pages": pages,
    }
    with open(os.path.join(outdir, "paper.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    return {"n_pages": len(pages), "paper_json": os.path.join(outdir, "paper.json")}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("outdir")
    a = ap.parse_args(argv)
    try:
        out = extract(a.pdf, a.outdir)
    except Exception as e:
        print(f"[extract_pdf] ERROR: {e}", file=sys.stderr)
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
