#!/usr/bin/env python3
"""inspect_template.py <template.pptx|template.potx> <outdir>

Round-2 addition for Challenge 09 (template adaptation). Reads a PowerPoint
template and dumps its slide masters, layouts and placeholder structure to
template_info.json, so the agent can see which layout/placeholder to target
instead of guessing. This makes the template's inheritance structure
inspectable (a step toward "母版继承可查"); actual content filling still
uses python-pptx.

Note: a .potx can be opened by python-pptx as a presentation (it is a pptx
with no slides). If no template file exists yet, this script reports that
clearly instead of failing silently.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from pptx import Presentation


def inspect(path, outdir):
    os.makedirs(outdir, exist_ok=True)
    info = {"template": os.path.basename(path)}
    if not os.path.isfile(path):
        info["error"] = "template file not found"
    else:
        prs = Presentation(path)
        masters = []
        for mi, master in enumerate(prs.slide_masters):
            layouts = []
            for li, layout in enumerate(master.slide_layouts):
                phs = []
                for ph in layout.placeholders:
                    phs.append({
                        "idx": ph.placeholder_format.idx,
                        "type": str(ph.placeholder_format.type),
                        "name": ph.name,
                    })
                layouts.append({"index": li, "name": layout.name,
                                "placeholders": phs})
            masters.append({"index": mi, "name": master.name,
                            "layouts": layouts})
        info["n_masters"] = len(masters)
        info["masters"] = masters
        info["n_slides"] = len(prs.slides._sldIdLst)  # existing slides in template
    with open(os.path.join(outdir, "template_info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=2)
    return info


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("template"); ap.add_argument("outdir")
    a = ap.parse_args(argv)
    info = inspect(a.template, a.outdir)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"[{os.path.basename(__file__)}] ERROR: invalid input: {e}",
              file=sys.stderr)
        sys.exit(2)
