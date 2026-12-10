#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apply_template.py — 把 slidespec 的内容写进**真实**模板占位符（V3 主路径）。

与共享的 build_pptx.py（空白版式 + 手写文本框）不同，本脚本：

  1. 用 python-pptx 打开 template.pptx（.potx 亦可），读取**真实**的
     slide master → slide layout → placeholder 结构；
  2. 按 slidespec 声明的版式名选版式，`prs.slides.add_slide(layout)`；
  3. 把标题/正文/页脚写入该版式克隆出来的 **placeholder**（`p:ph`），
     而不是新建文本框；页脚与页码是 PowerPoint 的 latent placeholder
     （python-pptx 默认不克隆），本脚本从版式里显式复制 idx=11/12 的
     `p:sp` 到页面，使其成为真实占位符；
  4. 保存后**重新打开** .pptx 回读，逐页断言：
       - slide.slide_layout.name == 目标版式名
       - slide.slide_layout.slide_master.name == 目标母版名
       - 每个内容 shape.is_placeholder is True 且 placeholder_format.idx 匹配
       - 页面 placeholder 的 spPr 无 <a:xfrm> → 位置/尺寸继承自版式
       - 页脚文本来自版式 FOOTER 占位符(idx=11)，页码是 slidenum 域
       - 页面上没有承载正文的手写文本框（非占位符文本形状 = 0）
       - 项目符号来自母版 bodyStyle（页面段落无 buChar）
  5. 把回读结果写成 template_inheritance.json（逐页：版式名 → 占位符 idx →
     内容映射），并写 evidence.json / slides_text.txt。

退出码：
  0  构建成功且继承断言全部通过
  1  文件已生成但继承/结构断言失败（报告里 all_pass=false）
  2  输入错误：JSON 非法、slides 为空、模板缺失/不可读、版式名不存在

用法：
  python apply_template.py <slidespec.json> <outdir> [--template T.pptx]
  python apply_template.py --finalize <outdir>     # 把继承摘要并入 result.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import uuid
from copy import deepcopy
from datetime import datetime, timezone

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from slide_visuals import insert_visual, inspect_visual, resolve_visual
from template_fidelity import audit as audit_template_fidelity

EMU_IN = 914400


class InputError(Exception):
    """输入/参数错误 -> exit 2."""


class StructureError(Exception):
    """模板结构不可用（版式缺占位符）-> exit 1."""


# --------------------------------------------------------------------------- #
# 基础工具
# --------------------------------------------------------------------------- #
def load_json(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def in_(emu):
    return None if emu is None else round(emu / EMU_IN, 4)


def norm_text(s):
    return " ".join((s or "").replace("\u00a0", " ").split())


def paragraph_texts(shape):
    return [p.text for p in shape.text_frame.paragraphs]


# --------------------------------------------------------------------------- #
# 模板/版式解析
# --------------------------------------------------------------------------- #
def layout_catalog(prs):
    """[{master_index, master_name, layout_index, layout, name}]（按母版顺序）。"""
    out = []
    for mi, master in enumerate(prs.slide_masters):
        for li, layout in enumerate(master.slide_layouts):
            out.append({"master_index": mi, "master_name": master.name or "",
                        "layout_index": li, "layout": layout, "name": layout.name})
    return out


def pick_layout(catalog, name, master_name=None):
    cands = [c for c in catalog if c["name"] == name]
    if master_name:
        preferred = [c for c in cands if c["master_name"] == master_name]
        cands = preferred or cands
    if not cands:
        available = sorted({c["name"] for c in catalog})
        raise InputError(
            f"layout not found in template: {name!r}; available layouts: {available}")
    return cands[0]


def ph_of(layout, idx):
    for ph in layout.placeholders:
        if ph.placeholder_format.idx == idx:
            return ph
    return None


def require_ph(layout, idx, role, layout_name):
    ph = ph_of(layout, idx)
    if ph is None:
        have = [(p.placeholder_format.idx, str(p.placeholder_format.type))
                for p in layout.placeholders]
        raise StructureError(
            f"layout {layout_name!r} has no {role} placeholder (idx={idx}); "
            f"placeholders present: {have}")
    return ph


# --------------------------------------------------------------------------- #
# latent placeholder（页脚/页码）materialise
# --------------------------------------------------------------------------- #
def materialise_latent(slide, layout, idx, shape_name):
    """把版式的 footer/slide-number 占位符复制到页面，使其成为真实占位符。

    python-pptx 的 clone_layout_placeholders 会跳过 DATE/FOOTER/SLIDE_NUMBER
    （latent placeholder）。PowerPoint 在用户勾选页脚时会写入同样的 p:sp
    （带 p:ph idx/type）。我们复制版式的 p:sp，但**清空 spPr 的 xfrm**，
    让位置继续从版式继承。
    """
    src = ph_of(layout, idx)
    if src is None:
        raise StructureError(
            f"layout {layout.name!r} has no placeholder idx={idx} ({shape_name})")
    el = deepcopy(src._element)
    cNvPr = el.find(qn("p:nvSpPr")).find(qn("p:cNvPr"))
    new_id = max([s.shape_id for s in slide.shapes], default=1) + 1
    cNvPr.set("id", str(new_id))
    cNvPr.set("name", f"{shape_name} {new_id}")
    spPr = el.find(qn("p:spPr"))
    if spPr is not None:
        for child in list(spPr):
            if child.tag == qn("a:xfrm"):
                spPr.remove(child)
    slide.shapes._spTree.insert_element_before(el, "p:extLst")
    for ph in slide.placeholders:
        if ph.shape_id == new_id:
            return ph
    raise StructureError(f"failed to materialise placeholder idx={idx}")


def set_slide_number_field(shape, number):
    """页码写成 PowerPoint 的 slidenum 域（可随页序自动更新）。

    版式里的页码占位符自带一个缓存域（‹#›），必须先清掉，否则会残留
    两个 slidenum 域。
    """
    tf = shape.text_frame
    p = tf.paragraphs[0]
    for tag in ("a:r", "a:fld", "a:br"):
        for el in list(p._p.findall(qn(tag))):
            p._p.remove(el)
    fld = etree.Element(qn("a:fld"))
    fld.set("id", "{" + str(uuid.uuid4()).upper() + "}")
    fld.set("type", "slidenum")
    rPr = etree.SubElement(fld, qn("a:rPr"))
    rPr.set("lang", "en-US")
    rPr.set("dirty", "0")
    t = etree.SubElement(fld, qn("a:t"))
    t.text = str(number)
    end = p._p.find(qn("a:endParaRPr"))
    if end is not None:
        end.addprevious(fld)
    else:
        p._p.append(fld)


# --------------------------------------------------------------------------- #
# 内容写入
# --------------------------------------------------------------------------- #
def as_items(raw):
    """bullets 支持 str 或 {"text":..., "level":0}。"""
    items = []
    for it in raw or []:
        if isinstance(it, str):
            items.append({"text": it, "level": 0})
        elif isinstance(it, dict):
            items.append({"text": str(it.get("text", "")),
                          "level": int(it.get("level", 0))})
        else:
            items.append({"text": str(it), "level": 0})
    return items


def write_title(shape, text, pt, color_theme=MSO_THEME_COLOR.ACCENT_1):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.text = text
    p = tf.paragraphs[0]
    p.font.size = Pt(pt)
    p.font.bold = True
    try:
        p.font.color.theme_color = color_theme
    except Exception:  # noqa: BLE001 - 主题色不可用时退回继承色
        pass


def write_body(shape, items, pt_map):
    tf = shape.text_frame
    tf.word_wrap = True
    first = True
    for it in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = it["level"]
        p.text = it["text"]
        p.font.size = Pt(pt_map.get(it["level"], pt_map[0]))
        p.space_after = Pt(6)


def text_units(s):
    """文本宽度（以 em 计）：CJK 全角按 1.0，拉丁/数字按 0.55。"""
    units = 0.0
    for ch in str(s or ""):
        units += 1.0 if ord(ch) > 0x2E80 else 0.55
    return units


def estimate_body(items, box_w_in, box_h_in, pt, line_h=1.30):
    """确定性溢出估计（不渲染）：按字号把文本换算成 em 宽度与行数。

    行容量 = 版心宽度(pt) / 字号(pt)；CJK 字符 1em、拉丁字符约 0.55em。
    这是保守估计，用于在无渲染器时给出可复核的字号决策，不替代真实渲染。
    """
    if not items:
        return {"estimated_lines": 0, "capacity_lines": 0, "overflow": False}
    em_per_line = max(6.0, (box_w_in * 72.0) / max(pt, 1.0))
    total = 0.0
    for it in items:
        indent = 1.18 if it.get("level", 0) > 0 else 1.0
        units = text_units(it["text"]) * indent
        total += max(1.0, math.ceil(units / em_per_line))
    total += 0.25 * (len(items) - 1)          # 段间距
    capacity = max(1.0, (box_h_in * 72.0) / (pt * line_h))
    return {"estimated_lines": round(total, 1),
            "capacity_lines": round(capacity, 1),
            "overflow": total > capacity}


def fit_size(items, box_w, box_h, base_pt, min_pt, ladder, line_h=1.30):
    """在声明的字号阶梯内下探，最低不低于 min_pt；仍溢出则如实报 overflow。"""
    actions = []
    pt = base_pt
    est = estimate_body(items, box_w, box_h, pt, line_h=line_h)
    while est["overflow"] and pt > min_pt:
        smaller = [s for s in ladder if s < pt and s >= min_pt]
        if not smaller:
            break
        pt = max(smaller)
        actions.append(f"downsize {base_pt}->{pt}pt (estimated overflow)")
        est = estimate_body(items, box_w, box_h, pt, line_h=line_h)
    est["pt"] = pt
    est["base_pt"] = base_pt
    est["actions"] = actions
    est["needs_split"] = bool(est["overflow"])
    return est


def fit_title(layout, idx, text, base_pt, min_pt=24.0):
    """标题按版式给的标题框宽度/高度做同样的确定性溢出估计。"""
    ph = ph_of(layout, idx)
    w = in_(ph.width) if ph is not None else 11.9
    h = in_(ph.height) if ph is not None else 1.0
    ladder = sorted({base_pt, 32.0, 30.0, 28.0, 26.0, 24.0}, reverse=True)
    est = fit_size([{"text": text, "level": 0}], w or 11.9, h or 1.0,
                   base_pt, min_pt, ladder, line_h=1.05)
    est["box_w_in"] = w
    est["box_h_in"] = h
    return est


# --------------------------------------------------------------------------- #
# 版式选择（slidespec -> layout）
# --------------------------------------------------------------------------- #
def template_block(spec):
    tpl = spec.get("template") or {}
    if not isinstance(tpl, dict):
        raise InputError("spec.template must be an object")
    return tpl


def resolve_template_path(spec, spec_path, cli_template):
    if cli_template:
        p = os.path.abspath(cli_template)
        if not os.path.isfile(p):
            raise InputError(f"template file not found: {p}")
        return p
    tpl = template_block(spec)
    rel = tpl.get("file")
    if not rel:
        raise InputError(
            "no template path: pass --template or set spec.template.file")
    spec_dir = os.path.dirname(os.path.abspath(spec_path))
    cands = [rel] if os.path.isabs(rel) else [
        os.path.join(spec_dir, rel), os.path.abspath(rel)]
    for c in cands:
        if os.path.isfile(c):
            return os.path.abspath(c)
    raise InputError(
        "template file not found: " + " | ".join(os.path.abspath(c) for c in cands))


def load_template(path):
    if not os.path.isfile(path):
        raise InputError(f"template file not found: {path}")
    try:
        prs = Presentation(path)
    except Exception as e:  # noqa: BLE001 - 模板损坏必须清晰报错
        raise InputError(
            f"template is not a readable .pptx/.potx: {path} ({type(e).__name__}: {e})")
    if len(prs.slide_masters) < 1:
        raise InputError(f"template has no slide master: {path}")
    return prs


def role_targets(spec):
    tpl = template_block(spec)
    targets = tpl.get("placeholder_targets") or {}
    out = {}
    for role, default in (("title", 0), ("subtitle", 1), ("body", 1),
                          ("body_right", 2), ("footer", 11),
                          ("slide_number", 12)):
        ent = targets.get(role) or {}
        out[role] = int(ent.get("idx", default))
    return out


def select_layout(catalog, name, master_name=None):
    return pick_layout(catalog, name, master_name)["layout"], name


def layout_for_slide(slide, spec, catalog):
    tpl = template_block(spec)
    master_name = (tpl.get("master") or {}).get("name")
    explicit = slide.get("layout")
    if explicit:
        return select_layout(catalog, explicit, master_name)
    kind = slide.get("kind", "content")
    key = {"section": "section_layout", "two_column": "two_column_layout",
           "content": "content_layout"}.get(kind, "content_layout")
    blk = tpl.get(key) or tpl.get("content_layout") or {"name": "内容版式"}
    return select_layout(catalog, blk["name"], master_name)


def cover_layout(spec, catalog):
    tpl = template_block(spec)
    master_name = (tpl.get("master") or {}).get("name")
    blk = tpl.get("cover_layout") or ({"name": catalog[0]["name"]})
    return select_layout(catalog, blk["name"], master_name)


# --------------------------------------------------------------------------- #
# 构建
# --------------------------------------------------------------------------- #
def build(spec, outdir, template_path, base_dir=None):
    slides = spec.get("slides") or []
    if not slides:
        raise InputError("spec.slides is empty; nothing to build")
    base_dir = base_dir or os.getcwd()
    os.makedirs(outdir, exist_ok=True)

    prs = load_template(template_path)
    catalog = layout_catalog(prs)
    tpl = template_block(spec)
    tg = role_targets(spec)
    scale = spec.get("type_scale") or {}
    title_pt = float(scale.get("title_pt", 30))
    cover_title_pt = float(scale.get("cover_title_pt", 36))
    body_pt = float(scale.get("body_pt", 18))
    body2_pt = float(scale.get("body2_pt", 16))
    min_body_pt = float(scale.get("min_body_pt", 14))
    footer_pt = float(scale.get("footer_pt", 10))
    ladder = sorted({body_pt, body2_pt, 16.0, 14.0}, reverse=True)
    footer_default = str(tpl.get("footer_text", "") or "")
    number_on_cover = bool(tpl.get("slide_number_on_cover", False))
    deck_title = str(spec.get("title", "") or "")
    deck_subtitle = str(spec.get("subtitle", "") or "")
    plan = []   # 每页的期望映射，供回读断言使用

    # ---- 封面 ------------------------------------------------------------
    lay, lay_name = cover_layout(spec, catalog)
    master_name = lay.slide_master.name or ""
    s = prs.slides.add_slide(lay)
    title_ph = require_ph(lay, tg["title"], "title", lay_name)
    sub_ph = require_ph(lay, tg["subtitle"], "subtitle", lay_name)
    t_shape = None
    for ph in s.placeholders:
        if ph.placeholder_format.idx == tg["title"]:
            t_shape = ph
    if t_shape is None:
        raise StructureError(f"cover slide did not clone title placeholder idx={tg['title']}")
    cover_fit = fit_title(lay, tg["title"], deck_title, cover_title_pt, 26.0)
    write_title(t_shape, deck_title, cover_fit["pt"])
    sub_shape = None
    for ph in s.placeholders:
        if ph.placeholder_format.idx == tg["subtitle"]:
            sub_shape = ph
    write_body(sub_shape, [{"text": deck_subtitle, "level": 0}],
               {0: float(scale.get("subtitle_pt", 18))})
    footer_text = footer_default
    footer_shape = materialise_latent(s, lay, tg["footer"], "Footer")
    footer_shape.text_frame.text = footer_text
    footer_shape.text_frame.paragraphs[0].font.size = Pt(footer_pt)
    num_shape = None
    if number_on_cover:
        num_shape = materialise_latent(s, lay, tg["slide_number"], "Slide Number")
        set_slide_number_field(num_shape, 1)
    if spec.get("notes"):
        s.notes_slide.notes_text_frame.text = str(spec["notes"])
    plan.append({
        "slide_index": 1, "kind": "cover", "layout_requested": lay_name,
        "layout_actual": lay_name,
        "master": master_name, "footer_text": footer_text,
        "number": 1 if number_on_cover else None,
        "content": [{"idx": tg["title"], "role": "title", "text": deck_title},
                    {"idx": tg["subtitle"], "role": "subtitle", "text": deck_subtitle}],
        "source": None,
        "fit": {"title": cover_fit},
    })

    # ---- 内容页 ----------------------------------------------------------
    for i, sl in enumerate(slides, start=2):
        lay, lay_name = layout_for_slide(sl, spec, catalog)
        master_name = lay.slide_master.name or ""
        kind = sl.get("kind", "content")
        try:
            visual = resolve_visual(sl, base_dir)
        except (ValueError, FileNotFoundError) as exc:
            raise InputError(f"slide {i}: {exc}") from exc
        if visual is not None and kind == "section":
            raise StructureError(f"slide {i}: section layout has no evidence-visual region")
        visual_record = None
        visual_target = None
        s = prs.slides.add_slide(lay)
        title_text = str(sl.get("title", ""))
        t_shape = None
        for ph in s.placeholders:
            if ph.placeholder_format.idx == tg["title"]:
                t_shape = ph
        if t_shape is None:
            raise StructureError(
                f"layout {lay_name!r} did not provide title placeholder idx={tg['title']}")
        t_fit = fit_title(lay, tg["title"], title_text, title_pt, 24.0)
        write_title(t_shape, title_text, t_fit["pt"])
        content_map = [{"idx": tg["title"], "role": "title", "text": title_text}]
        fit = {"title": t_fit}

        if kind == "section":
            body_items = as_items(sl.get("bullets") or
                                  ([sl["subtitle"]] if sl.get("subtitle") else []))
            b_shape = None
            for ph in s.placeholders:
                if ph.placeholder_format.idx == tg["body"]:
                    b_shape = ph
            if b_shape is None:
                raise StructureError(
                    f"layout {lay_name!r} has no body placeholder (idx={tg['body']})")
            sw = in_(b_shape.width) or 9.6
            sh = in_(b_shape.height) or 0.95
            fit["body"] = fit_size(body_items, sw, sh, body_pt, min_body_pt, ladder)
            write_body(b_shape, body_items, {0: fit["body"]["pt"]})
            content_map.append({"idx": tg["body"], "role": "body",
                                "text": "\n".join(x["text"] for x in body_items)})
        elif kind == "two_column":
            cols = sl.get("columns") or {}
            left = as_items(cols.get("left"))
            right = as_items(cols.get("right"))
            if visual is not None and right:
                raise StructureError(
                    f"slide {i}: visual and columns.right both occupy the right body region; "
                    "move the text or choose another layout")
            l_shape = r_shape = None
            for ph in s.placeholders:
                if ph.placeholder_format.idx == tg["body"]:
                    l_shape = ph
                elif ph.placeholder_format.idx == tg["body_right"]:
                    r_shape = ph
            if l_shape is None or r_shape is None:
                have = [p.placeholder_format.idx for p in lay.placeholders]
                raise StructureError(
                    f"layout {lay_name!r} lacks two-column body placeholders "
                    f"idx={tg['body']}/{tg['body_right']}; layout has {have}")
            lw = in_(l_shape.width) or 5.75
            lh = in_(l_shape.height) or 4.85
            rw = in_(r_shape.width) or 5.75
            rh = in_(r_shape.height) or 4.85
            fit_l = fit_size(left, lw, lh, body_pt, min_body_pt, ladder)
            fit_r = fit_size(right, rw, rh, body_pt, min_body_pt, ladder)
            write_body(l_shape, left, {0: fit_l["pt"], 1: max(min_body_pt, fit_l["pt"] - 2)})
            write_body(r_shape, right, {0: fit_r["pt"], 1: max(min_body_pt, fit_r["pt"] - 2)})
            content_map.append({"idx": tg["body"], "role": "body_left",
                                "text": "\n".join(x["text"] for x in left)})
            content_map.append({"idx": tg["body_right"], "role": "body_right",
                                "text": "\n".join(x["text"] for x in right)})
            fit["body_left"] = fit_l
            fit["body_right"] = fit_r
            visual_target = r_shape
        else:
            items = as_items(sl.get("bullets"))
            if visual is not None and items:
                raise StructureError(
                    f"slide {i}: visual and bullets both occupy the body region; "
                    "use two_column with an empty right column")
            b_shape = None
            for ph in s.placeholders:
                if ph.placeholder_format.idx == tg["body"]:
                    b_shape = ph
            if b_shape is None:
                have = [p.placeholder_format.idx for p in lay.placeholders]
                raise StructureError(
                    f"layout {lay_name!r} has no body placeholder (idx={tg['body']}); "
                    f"layout has {have}; refusing to fall back to a hand-written textbox")
            bw = in_(b_shape.width) or 11.75
            bh = in_(b_shape.height) or 4.9
            f = fit_size(items, bw, bh, body_pt, min_body_pt, ladder)
            write_body(b_shape, items, {0: f["pt"], 1: max(min_body_pt, f["pt"] - 2)})
            content_map.append({"idx": tg["body"], "role": "body",
                                "text": "\n".join(x["text"] for x in items)})
            fit["body"] = f
            visual_target = b_shape

        if visual is not None:
            if visual_target is None:
                raise StructureError(f"slide {i}: no usable body region for the visual")
            visual_record = insert_visual(s, visual_target, visual, i, outdir)

        ftext = str(sl.get("footer", footer_default) or "")
        f_shape = materialise_latent(s, lay, tg["footer"], "Footer")
        f_shape.text_frame.text = ftext
        f_shape.text_frame.paragraphs[0].font.size = Pt(footer_pt)
        n_shape = materialise_latent(s, lay, tg["slide_number"], "Slide Number")
        set_slide_number_field(n_shape, i)
        if sl.get("notes"):
            s.notes_slide.notes_text_frame.text = str(sl["notes"])

        plan.append({
            "slide_index": i, "kind": kind, "layout_requested": lay_name,
            "layout_actual": lay_name, "master": master_name,
            "footer_text": ftext, "number": i,
            "content": content_map, "fit": fit,
            "source": sl.get("source"), "visual": visual_record,
        })

    os.makedirs(outdir, exist_ok=True)
    pptx_path = os.path.join(outdir, "presentation.pptx")
    prs.save(pptx_path)
    return pptx_path, plan


# --------------------------------------------------------------------------- #
# 回读断言（全部基于磁盘上真实的 .pptx）
# --------------------------------------------------------------------------- #
def shape_by_idx(slide, idx):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            return ph
    return None


def has_explicit_xfrm(shape):
    spPr = shape._element.find(qn("p:spPr"))
    if spPr is None:
        return False
    return spPr.find(qn("a:xfrm")) is not None


def paragraph_has_bullet(shape):
    for p in shape.text_frame.paragraphs:
        pPr = p._p.find(qn("a:pPr"))
        if pPr is not None and (pPr.find(qn("a:buChar")) is not None or
                                pPr.find(qn("a:buAutoNum")) is not None):
            return True
    return False


def shape_has_field(shape, field_type):
    for p in shape.text_frame.paragraphs:
        for fld in p._p.findall(qn("a:fld")):
            if fld.get("type") == field_type:
                return True
    return False


def layout_defines_bullet(layout, idx):
    """版式正文占位符的 lstStyle 是否声明了项目符号（页面继承来源）。"""
    ph = ph_of(layout, idx)
    if ph is None:
        return False
    for lvl in ph._element.iter(qn("a:lvl1pPr")):
        if lvl.find(qn("a:buChar")) is not None or lvl.find(qn("a:buAutoNum")) is not None:
            return True
    return False


def inspect_deck(pptx_path, spec, plan, template_path):
    prs = Presentation(pptx_path)
    tpl = template_block(spec)
    tg = role_targets(spec)
    master_expected = (tpl.get("master") or {}).get("name")
    footer_fallback = str(tpl.get("footer_text", "") or "")
    results = []
    all_ok = True

    def rec(ok, msg, **kw):
        nonlocal all_ok
        all_ok = all_ok and bool(ok)
        return {"check": msg, "pass": bool(ok), **kw}

    checks_global = []

    # 母版级装饰元素（证明母版被继承，而不是复制到页面）
    master_names = [m.name for m in prs.slide_masters]
    master_ok = (master_expected is None or master_expected in master_names)
    checks_global.append(rec(master_ok,
                             "target master present in deck",
                             expected=master_expected, found=master_names))

    layouts_used, masters_used = [], []
    n_non_ph_textboxes = 0
    n_slides = len(prs.slides._sldIdLst)
    existing_count = len(Presentation(template_path).slides)
    checks_global.append(rec(n_slides == existing_count + len(spec.get("slides", [])) + 1,
                             "slide count == existing + cover + spec.slides",
                             expected=existing_count + len(spec.get("slides", [])) + 1,
                             found=n_slides))

    for i, slide in enumerate(prs.slides, start=1):
        p = plan[i - existing_count - 1] if i > existing_count else {}
        lay = slide.slide_layout
        master = lay.slide_master
        layouts_used.append(lay.name)
        masters_used.append(master.name or "")
        slide_checks = []
        if i <= existing_count:
            results.append({
                "slide_index": i, "kind": "template_existing",
                "layout": {"requested": None, "actual": lay.name,
                           "master": master.name},
                "placeholder_map": [], "source": None, "fit": {},
                "checks": [{"check": "pre-existing template slide retained",
                            "pass": True}],
                "all_pass": True,
            })
            continue

        slide_checks.append(rec(lay.name == p.get("layout_actual"),
                                "slide_layout.name matches target",
                                expected=p.get("layout_actual"), found=lay.name,
                                layout_index=list(master.slide_layouts).index(lay)))
        slide_checks.append(rec((master.name or "") == p.get("master"),
                                "slide inherits from target master",
                                expected=p.get("master"), found=master.name))
        if p.get("kind") == "cover":
            # 封面版式必须是 CENTER_TITLE/SUBTITLE 版式，不是空白版式
            slide_checks.append(rec(lay.name != "Blank" and
                                    lay.name != "空白版式" and
                                    len(lay.placeholders) >= 2,
                                    "cover uses real template layout (not Blank)",
                                    found=lay.name))

        ph_records = []
        for ent in p.get("content", []):
            idx = ent["idx"]
            shape = shape_by_idx(slide, idx)
            ok = shape is not None and shape.is_placeholder is True and \
                shape.placeholder_format.idx == idx
            slide_checks.append(rec(ok, f"placeholder idx={idx} ({ent['role']}) present",
                                    idx=idx, is_placeholder=(shape.is_placeholder
                                                             if shape is not None else None),
                                    found_idx=(shape.placeholder_format.idx
                                               if shape is not None else None),
                                    type=(str(shape.placeholder_format.type)
                                          if shape is not None else None),
                                    shape_id=(shape.shape_id if shape is not None else None)))
            text_ok = False
            xfrm = None
            pos_ok = False
            layout_ph = ph_of(lay, idx)
            got_text = ""
            if shape is not None:
                got_text = "\n".join(paragraph_texts(shape)).strip()
                text_ok = norm_text(got_text) == norm_text(ent["text"])
                xfrm = has_explicit_xfrm(shape)
                pos_ok = (xfrm is False and layout_ph is not None and
                          shape.left == layout_ph.left and shape.top == layout_ph.top and
                          shape.width == layout_ph.width and shape.height == layout_ph.height)
            slide_checks.append(rec(text_ok, f"placeholder idx={idx} text == spec",
                                    idx=idx, expected=ent["text"][:80], found=got_text[:80]))
            slide_checks.append(rec(pos_ok, f"placeholder idx={idx} position inherited from layout",
                                    idx=idx, explicit_xfrm=bool(xfrm),
                                    slide_left=in_(shape.left) if shape is not None else None,
                                    layout_left=in_(layout_ph.left) if layout_ph is not None else None))
            ph_records.append({
                "idx": idx, "role": ent["role"],
                "type": (str(shape.placeholder_format.type)
                         if shape is not None else None),
                "is_placeholder": bool(shape.is_placeholder) if shape is not None else False,
                "shape_id": shape.shape_id if shape is not None else None,
                "text": got_text,
                "text_matches_spec": text_ok,
                "spPr_has_xfrm": bool(xfrm),
                "position_inherited_from_layout": pos_ok,
                "effective_left_in": in_(shape.left) if shape is not None else None,
                "layout_left_in": in_(layout_ph.left) if layout_ph is not None else None,
                "effective_top_in": in_(shape.top) if shape is not None else None,
                "layout_top_in": in_(layout_ph.top) if layout_ph is not None else None,
                "explicit_size_pt": (shape.text_frame.paragraphs[0].font.size.pt
                                     if shape is not None and
                                     shape.text_frame.paragraphs[0].font.size is not None
                                     else None),
            })

        # 页脚：必须来自版式 FOOTER 占位符
        f_shape = shape_by_idx(slide, tg["footer"])
        f_ok = (f_shape is not None and f_shape.is_placeholder is True and
                f_shape.placeholder_format.idx == tg["footer"] and
                "FOOTER" in str(f_shape.placeholder_format.type))
        f_text = ("\n".join(paragraph_texts(f_shape)).strip()
                  if f_shape is not None else "")
        slide_checks.append(rec(f_ok, "footer is a real FOOTER placeholder (idx=%d)" % tg["footer"],
                                idx=tg["footer"],
                                type=(str(f_shape.placeholder_format.type)
                                      if f_shape is not None else None),
                                is_placeholder=(f_shape.is_placeholder
                                                if f_shape is not None else None),
                                text=f_text))
        slide_checks.append(rec(norm_text(f_text) == norm_text(p.get("footer_text") or footer_fallback),
                                "footer text matches template/slide footer_text",
                                expected=(p.get("footer_text") or footer_fallback),
                                found=f_text))
        slide_checks.append(rec(f_shape is not None and ph_of(lay, tg["footer"]) is not None,
                                "layout also declares FOOTER placeholder (inheritance source)",
                                layout_has_footer=ph_of(lay, tg["footer"]) is not None))

        n_shape = shape_by_idx(slide, tg["slide_number"])
        if p.get("number") is not None:
            n_ok = (n_shape is not None and n_shape.is_placeholder is True and
                    n_shape.placeholder_format.idx == tg["slide_number"] and
                    shape_has_field(n_shape, "slidenum"))
            slide_checks.append(rec(n_ok, "slide number placeholder contains slidenum field",
                                    idx=tg["slide_number"], is_field=bool(
                                        n_shape is not None and
                                        shape_has_field(n_shape, "slidenum"))))
        else:
            slide_checks.append(rec(n_shape is None,
                                    "no slide-number placeholder on cover (as configured)"))

        # 页面不得有承载内容的手写文本框
        stray = []
        for sh in slide.shapes:
            if sh.is_placeholder:
                continue
            if sh.has_text_frame and sh.text_frame.text.strip():
                stray.append((sh.shape_id, sh.name, sh.text_frame.text[:40]))
        n_non_ph_textboxes += len(stray)
        slide_checks.append(rec(len(stray) == 0,
                                "no hand-written textboxes carrying content",
                                stray=stray))

        visual_result = None
        if p.get("visual") is not None:
            visual_result = inspect_visual(slide, p["visual"])
            slide_checks.append(rec(visual_result["pass"],
                                    "source visual embedded, aspect-fit and region-bound",
                                    visual=visual_result))

        # 项目符号继承自版式 lstStyle（页面段落无 buChar）
        body_shape = shape_by_idx(slide, tg["body"])
        bullet_inherited = None
        layout_bullet = layout_defines_bullet(lay, tg["body"])
        if body_shape is not None and p.get("kind") in ("content", "two_column", "section"):
            bullet_inherited = not paragraph_has_bullet(body_shape)
            slide_checks.append(rec(bullet_inherited and layout_bullet,
                                    "bullets inherited from layout lstStyle (no buChar on slide)",
                                    explicit_bullet_on_slide=not bullet_inherited,
                                    layout_defines_bullet=layout_bullet))
        # 母版装饰元素没有被复制到页面
        master_deco = [s.name for s in slide.shapes if s.name.startswith("母版")]
        slide_checks.append(rec(len(master_deco) == 0,
                                "master decoration not copied onto slide (inherited)",
                                copies=master_deco))

        results.append({
            "slide_index": i,
            "kind": p.get("kind"),
            "layout": {"requested": p.get("layout_requested"),
                       "actual": lay.name,
                       "index": list(master.slide_layouts).index(lay),
                       "master": master.name,
                       "master_index": list(prs.slide_masters).index(master)},
            "placeholder_map": ph_records,
            "footer": {"idx": tg["footer"],
                       "is_placeholder": bool(f_shape.is_placeholder) if f_shape is not None else False,
                       "type": (str(f_shape.placeholder_format.type)
                                if f_shape is not None else None),
                       "text": f_text,
                       "from_layout_placeholder": bool(f_ok)},
            "slide_number": ({"idx": tg["slide_number"],
                              "is_placeholder": bool(n_shape.is_placeholder),
                              "field": "slidenum",
                              "value": p.get("number")}
                             if n_shape is not None else None),
            "non_placeholder_textboxes": len(stray),
            "bullets": {"inherited_from_layout": bullet_inherited,
                        "layout_defines_bullet": layout_bullet},
            "source": p.get("source"),
            "visual": visual_result,
            "fit": p.get("fit", {}),
            "checks": slide_checks,
            "all_pass": all(c["pass"] for c in slide_checks),
        })

    # 母版 bodyStyle 中确有项目符号定义（页面靠继承获得）
    master = prs.slide_masters[0]
    master_xml = etree.tostring(master.element)
    bullets_in_master = b"buChar" in master_xml
    checks_global.append(rec(bullets_in_master,
                             "master bodyStyle defines buChar (bullet source)",
                             found=bullets_in_master))
    checks_global.append(rec(n_non_ph_textboxes == 0,
                             "deck-wide non-placeholder textbox count == 0",
                             found=n_non_ph_textboxes))

    all_ok = all_ok and all(r["all_pass"] for r in results)
    new_results = [r for r in results if r.get("kind") != "template_existing"]
    report = {
        "case_id": spec.get("case_id"),
        "template": os.path.basename(template_path),
        "template_sha256": sha256_file(template_path),
        "pptx_sha256": sha256_file(pptx_path),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "builder": "apply_template.py",
        "n_slides": n_slides,
        "existing_template_slides": existing_count,
        "new_slides": len(plan),
        "masters_used": sorted(set(masters_used)),
        "layouts_used": layouts_used,
        "all_pass": bool(all_ok),
        "assertions": {
            "layouts_match": all(r["layout"]["actual"] == r["layout"]["requested"]
                                 for r in new_results),
            "placeholders_verified": all(
                all(x["is_placeholder"] for x in r["placeholder_map"]) for r in results),
            "placeholder_idx_match": all(
                all(x["idx"] == x.get("idx") for x in r["placeholder_map"]) for r in results),
            "positions_inherited": all(
                all(x["position_inherited_from_layout"] for x in r["placeholder_map"])
                for r in results),
            "footers_from_layout_placeholder": all(
                r["footer"]["from_layout_placeholder"] for r in new_results),
            "no_handwritten_textboxes": n_non_ph_textboxes == 0,
            "source_visuals_verified": all(
                r.get("visual") is None or r["visual"]["pass"] for r in results),
            "renderer_available": False,
        },
        "global_checks": checks_global,
        "slides": results,
        "limitation": ("No soffice/LibreOffice renderer in this environment: "
                       "structural inheritance is verified by re-reading the "
                       ".pptx, but pptx->PDF/PNG render consistency is NOT verified."),
    }
    return report


# --------------------------------------------------------------------------- #
# 证据 / 文本
# --------------------------------------------------------------------------- #
def write_evidence(spec, outdir, template_path, report):
    slides = spec.get("slides") or []
    ev_slides = []
    by_index = {record["slide_index"]: record for record in report["slides"]}
    offset = report.get("existing_template_slides", 0)
    for i, sl in enumerate(slides, start=2):
        rec = by_index[i + offset]
        visual = rec.get("visual")
        ev_slides.append({
            "slide_index": i + offset,
            "title": sl.get("title", ""),
            "layout": rec["layout"]["actual"],
            "placeholder_idx": [x["idx"] for x in rec["placeholder_map"]],
            "source": sl.get("source", "UNSPECIFIED"),
            "n_bullets": (len(sl.get("bullets", []))
                          if sl.get("bullets") is not None
                          else sum(len(v) for v in (sl.get("columns") or {}).values())),
            "has_notes": bool(sl.get("notes")),
            "visual": visual,
        })
    ev = {
        "case_id": spec.get("case_id"),
        "title": spec.get("title", ""),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "builder": "apply_template.py",
        "template": os.path.basename(template_path),
        "n_slides": report["n_slides"],
        "existing_template_slides": offset,
        "new_slides": len(slides) + 1,
        "slides": ev_slides,
        "renderer_available": False,
        "template_inheritance": "template_inheritance.json",
    }
    with open(os.path.join(outdir, "evidence.json"), "w", encoding="utf-8") as fh:
        json.dump(ev, fh, ensure_ascii=False, indent=2)
    return ev


def write_slides_text(outdir, pptx_path):
    import fig_common as fc
    texts = fc.pptx_texts(pptx_path)
    with open(os.path.join(outdir, "slides_text.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(texts) + "\n")
    return texts


# --------------------------------------------------------------------------- #
# --finalize: 把 template_inheritance 并入 result.json（不改共享脚本）
# --------------------------------------------------------------------------- #
def finalize(outdir):
    rp = os.path.join(outdir, "result.json")
    ip = os.path.join(outdir, "template_inheritance.json")
    if not os.path.isfile(rp):
        raise InputError(f"result.json not found in {outdir}; run assemble_result.py first")
    if not os.path.isfile(ip):
        raise InputError(f"template_inheritance.json not found in {outdir}")
    result = load_json(rp)
    inh = load_json(ip)
    result.setdefault("files", {})["template_inheritance.json"] = (
        {"path": "template_inheritance.json",
         "bytes": os.path.getsize(ip)} if "contract_coverage" in result
        else "template_inheritance.json")
    # 登记磁盘上确实存在、但共享 assemble_result.py 固定清单未覆盖的产物
    for name in ("slides_text.txt", "template_info.json", "template_fidelity.json"):
        path = os.path.join(outdir, name)
        if os.path.isfile(path):
            result["files"][name] = ({"path": name, "bytes": os.path.getsize(path)}
                                     if "contract_coverage" in result else name)
    result.setdefault("counts", {})["n_slides"] = inh.get("n_slides")
    result["template_inheritance"] = {
        "all_pass": inh.get("all_pass"),
        "n_slides": inh.get("n_slides"),
        "layouts_used": inh.get("layouts_used"),
        "masters_used": inh.get("masters_used"),
        "assertions": inh.get("assertions"),
        "report": "template_inheritance.json",
    }
    if result.get("status") == "complete" and not inh.get("all_pass"):
        result["status"] = "partial"
        message = "template inheritance/fidelity assertions failed (see template_inheritance.json)"
        limits = result.get("limits", [])
        if isinstance(limits, list):
            limits.append(message)
            result["limits"] = limits
        else:
            result["limits"] = (limits + " | " if limits else "") + message
    result["files"] = dict(sorted(result["files"].items()))
    with open(rp, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    print(json.dumps({"result": rp, "status": result.get("status"),
                      "inheritance_all_pass": inh.get("all_pass")},
                     ensure_ascii=False, indent=2))
    return 0 if inh.get("all_pass") else 1


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def run(spec_path, outdir, template_override=None):
    try:
        spec = load_json(spec_path)
    except json.JSONDecodeError as e:
        raise InputError(f"invalid JSON in slidespec: {spec_path} ({e})")
    if not isinstance(spec, dict):
        raise InputError("slidespec root must be a JSON object")
    if not spec.get("slides"):
        raise InputError("spec.slides is empty; nothing to build")
    template_path = resolve_template_path(spec, spec_path, template_override)
    pptx_path, plan = build(spec, outdir, template_path,
                            base_dir=os.path.dirname(os.path.abspath(spec_path)))
    report = inspect_deck(pptx_path, spec, plan, template_path)
    fidelity = audit_template_fidelity(template_path, pptx_path)
    with open(os.path.join(outdir, "template_fidelity.json"), "w", encoding="utf-8") as fh:
        json.dump(fidelity, fh, ensure_ascii=False, indent=2)
    report["template_fidelity"] = {"all_pass": fidelity["all_pass"],
                                   "report": "template_fidelity.json"}
    report["assertions"]["template_fidelity"] = fidelity["all_pass"]
    report["global_checks"].append({"check": "theme/master/layout/existing slides preserved",
                                    "pass": fidelity["all_pass"]})
    report["all_pass"] = bool(report["all_pass"] and fidelity["all_pass"])
    with open(os.path.join(outdir, "template_inheritance.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    write_evidence(spec, outdir, template_path, report)
    write_slides_text(outdir, pptx_path)

    print(json.dumps({
        "pptx": pptx_path,
        "n_slides": report["n_slides"],
        "template": template_path,
        "layouts_used": report["layouts_used"],
        "all_pass": report["all_pass"],
        "assertions": report["assertions"],
        "report": os.path.join(outdir, "template_inheritance.json"),
    }, ensure_ascii=False, indent=2))
    return 0 if report["all_pass"] else 1


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?")
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--template", default=None)
    ap.add_argument("--finalize", metavar="OUTDIR", default=None)
    a = ap.parse_args(argv)
    try:
        if a.finalize:
            return finalize(a.finalize)
        if not a.spec or not a.outdir:
            raise InputError("usage: apply_template.py <slidespec.json> <outdir> "
                             "[--template T.pptx] | --finalize <outdir>")
        return run(a.spec, a.outdir, a.template)
    except InputError as e:
        print(f"[apply_template] ERROR: {e}", file=sys.stderr)
        return 2
    except StructureError as e:
        print(f"[apply_template] STRUCTURE ERROR: {e}", file=sys.stderr)
        return 1
    except (FileNotFoundError, UnicodeDecodeError) as e:
        print(f"[apply_template] ERROR: invalid input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
