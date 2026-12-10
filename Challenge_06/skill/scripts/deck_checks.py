#!/usr/bin/env python3
"""CH06/CH08 V4 slide evidence, narrative and presentation-budget checks."""

from __future__ import annotations

import math
import re

import science_ir

PAPER_ROLES = {"问题", "方法", "结果", "限制", "结论"}


def audit(spec, material, strict_numbers=True, profile="paper"):
    report = science_ir.audit_spec(spec, material, strict_numbers)

    def error(kind, **detail):
        report["errors"].append({"type": kind, **detail})

    slides = spec.get("slides")
    if not isinstance(slides, list) or not slides:
        error("empty_slides")
        slides = []
    inventory = spec.get("source_inventory")
    if not isinstance(inventory, list) or not inventory:
        error("missing_source_inventory")
    else:
        material_norm = science_ir.norm_text(material)
        for index, item in enumerate(inventory):
            quote = science_ir.source_quote(item) if isinstance(item, dict) else ""
            if not quote:
                error("inventory_source_missing", index=index)
            elif not material.strip() or science_ir.norm_text(quote) not in material_norm:
                error("inventory_source_not_found", index=index, id=item.get("id"))

    roles = set()
    for index, slide in enumerate(slides):
        roles.add(slide.get("role"))
        if not str(slide.get("title", "")).strip():
            error("missing_slide_title", index=index)
        bullets = slide.get("bullets")
        if not isinstance(bullets, list) or not 2 <= len(bullets) <= 5:
            error("slide_bullet_count", index=index,
                  detail="2-5 evidence bullets required")
        if not str(slide.get("notes", "")).strip():
            error("missing_speaker_notes", index=index)
        visual = slide.get("visual")
        if visual is not None:
            if not isinstance(visual, dict):
                error("invalid_visual", index=index)
            else:
                quote = str(visual.get("source", ""))
                if not quote or science_ir.norm_text(quote) not in science_ir.norm_text(material):
                    error("visual_source_not_found", index=index)
                if not visual.get("path"):
                    error("visual_path_missing", index=index)
        if profile == "paper":
            source = str(slide.get("source", ""))
            if not re.search(r"\[Page\s+\d+\]", source, re.I):
                error("paper_page_locator_missing", index=index)
            if "｜" not in str(slide.get("title", "")):
                error("paper_claim_title_missing", index=index)
        elif profile == "report":
            if slide.get("evidence_strength") not in {"强", "中", "弱", "不适用"}:
                error("evidence_strength_missing", index=index)
            if "问答" not in str(slide.get("notes", "")):
                error("qa_notes_missing", index=index)

    if spec.get("require_visual") and not any(slide.get("visual") for slide in slides):
        error("required_visual_missing")

    if profile == "paper" and roles != PAPER_ROLES:
        for role in sorted(PAPER_ROLES - roles):
            error("paper_role_missing", role=role)
        for role in sorted(roles - PAPER_ROLES):
            error("paper_role_unknown", role=role)
    if profile == "report":
        brief = spec.get("brief", {})
        for key in ("goal", "audience"):
            if not str(brief.get(key, "")).strip():
                error("brief_field_missing", field=key)
        duration = brief.get("duration_minutes")
        pages = brief.get("pages")
        if not isinstance(duration, (int, float)) or duration <= 0:
            error("invalid_duration")
        if not isinstance(pages, int) or pages != len(slides):
            error("brief_page_count_mismatch", measured=len(slides), declared=pages)
        elif isinstance(duration, (int, float)) and not 2 <= pages <= math.ceil(duration / 3):
            error("presentation_time_budget_exceeded", pages=pages, duration=duration)

    report["deck_checks"] = [
        {"name": "source inventory and visual evidence", "pass": not any(
            e["type"] in {"missing_source_inventory", "inventory_source_not_found",
                          "visual_source_not_found", "visual_path_missing", "required_visual_missing"}
            for e in report["errors"])},
        {"name": "slide claims, bullets and notes complete", "pass": not any(
            e["type"] in {"missing_slide_title", "slide_bullet_count", "missing_speaker_notes"}
            for e in report["errors"])},
        {"name": "profile-specific narrative/budget constraints", "pass": not any(
            e["type"] in {"paper_role_missing", "paper_role_unknown", "paper_page_locator_missing",
                          "paper_claim_title_missing", "evidence_strength_missing", "qa_notes_missing",
                          "brief_field_missing", "invalid_duration", "brief_page_count_mismatch",
                          "presentation_time_budget_exceeded"}
            for e in report["errors"])},
    ]
    report["ok"] = not report["errors"]
    report["n_problems"] = len(report["errors"])
    return report
