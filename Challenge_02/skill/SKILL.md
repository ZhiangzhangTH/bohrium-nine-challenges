---
name: scientific-data-chart-svg
description: >
  Generate and edit traceable, editable scientific data charts (grouped bar,
  line, scatter, heatmap; optional error bars) from real source tables. Produces
  deterministic vector SVG with live <text>, PNG at the requested DPI, PDF, a
  per-series/per-row provenance map back to source fields, a source-anchoring
  report, a mechanical preflight report, and a script-assembled result.json.
  Use when a task asks for publication/report-ready charts and checks data
  encoding (bar height, point position, error-bar length, colour scale), axis
  labels/units, legend-to-series alignment, editable source files, export
  compliance, or figure-to-source traceability. Do not use for statistical
  method selection or significance calculation, pathway/mechanism schematics,
  poster layout, or photo-realistic illustration.
---

# Scientific data charts: deterministic, editable, source-traceable（V4）

This Skill turns a real source table into a structured `spec.json` and renders it
with a deterministic script. The model extracts values **verbatim** from the
source and records a `source` for every series (or every heatmap row); it must
never hand-draw the chart, round numbers, or hand-write `result.json`.

## Input / output contract

Read the runtime input first: `/input/case.json` and `task.md`. They define the
source-material location, the required output names, and the `output_contract`
keys. **Do not guess `output_contract` field names.** Copy the keys verbatim into
`spec.json` (or a separate `contract.json` passed with `--contract`). The
official hidden cases and their `output_contract` are not public; when the block
is absent, do not invent one — deliver `case_id`, status, files, verification,
source anchoring, counts, and limits, and state that the contract was not
provided.

For each case, produce:

| Artifact | Content |
|---|---|
| `figure.svg` | True vector, one editable `<text>` element per label (not outlined) |
| `figure.png` | Raster preview at `export.dpi` (default 300) |
| `figure.pdf` | Vector PDF for submission/inspection |
| `provenance.json` | `case_id`, `spec_sha256`, entity/relationship sources |
| `data_audit.json` / `data_mapping_resolved.json` | 逐行逐列源单元格绑定、单位/误差语义与 artist 回读结果 |
| `render_manifest.json` | 从 Matplotlib artist 读取的数值、轴、刻度和图例，不从像素估读 |
| `source_check.json` | 逐字原文与数值锚定，不只是来源标签存在 |
| `preflight.json` | Required/measured/pass for every mechanical check |
| `result.json` | V4 由 `result_contract.py` 组装；契约字段真实填写并镜像到根部，status 由检查决定 |

## Official resources

The challenge declares these platform resources (see `challenge.json`
`resources`): `scientific-python`, `official-deepseek-harness`, `pdf-text-tool`,
`pdf-render-tool`, `ocr-tool`, `latex-compiler`, `office-renderer`,
`browser-automation`, `font-discovery`.

**`font-discovery` (font availability).** Before rendering CJK labels, use the
official `font-discovery` resource, if the runtime exposes it, to list installed
families and confirm one of `Microsoft YaHei`, `SimHei`, `Noto Sans CJK SC`,
`Noto Sans SC`, or `Source Han Sans SC`. The renderer's font chain already puts
these first and keeps `DejaVu Sans` last; `font-discovery` is the diagnostic that
tells you whether the chosen family really exists. **Local snapshot (2026-12-09):
the official `font-discovery` tool is NOT present in this working environment
(no CLI and no `environment/resources.yaml`); we therefore did not run it.**
Instead we inspected `matplotlib.font_manager`: `Microsoft YaHei`, `SimHei`,
`Noto Sans SC`, and `DejaVu Sans` are installed locally, and the generated PNGs
were visually checked for CJK labels. On a host without any CJK font, labels will
render as boxes; in that case record the limitation and fall back to English
labels — never alter the data.

**`office-renderer` (Office preview).** This chart Skill's primary deliverables
are SVG/PNG/PDF; PDF and PNG already serve as the rendered preview. If a case's
`output_contract` explicitly requires an editable Office/slide artifact, use
`scripts/build_pptx.py` to build the `.pptx` and then the official
`office-renderer` to render a real PDF/PNG preview. **Local snapshot: the
official `office-renderer` is NOT present; no `.pptx` preview path was exercised
in V3.** Do not claim an Office preview exists unless it was actually rendered;
if the tool is missing, deliver the chart formats and mark the Office branch as
`partial`/unsupported in `result.json.limits`.

Other declared tools (`pdf-text-tool`, `pdf-render-tool`, `ocr-tool`,
`latex-compiler`, `browser-automation`) are not required by the chart pipeline.
`scientific-python` maps to the installed `matplotlib`/`numpy` stack.

## Workflow

V4 主路径是单入口 `run_pipeline_v4.py`：先做来源与逐单元格保真审计，再渲染，再回读 Matplotlib artist，最后按原始契约组装。任何审计失败都只能产出 `partial/blocked`，不能靠文件存在放行。

```bash
python /skills/weekly-skill/scripts/run_pipeline_v4.py /app/work/spec.json \
    /app/work/source_material.txt /app/output --contract /input/case.json
```

必需的 V4 字段：`source_table` 声明 CSV/TSV 路径、列名、单位与行数；`data.category_field/source_rows/unit` 声明类别与公共单位；`data_mapping[]` 每项包含 `channel`（x/y/y_error/color）、`glyph`、`series`、`field`、一基数据行 `source_rows`、`unit`，误差另有 `error_type`（SD/SE/CI 等）。系列写 `value_field/error_field`，类别顺序与源行一一对应。纯 PNG/JPEG 输入不猜数；没有可核验表格就 `blocked`。

`chart_audit.py` 的 source 阶段检查逐源单元格、单位和映射；full 阶段再读 `render_manifest.json` 中的真实 Matplotlib artist 数值、轴、刻度与图例。只有 PNG/JPEG 而没有数据表时不得视觉估读。`render_chart.py` 支持可选 `show_values=true`，把源值标在柱上；不会替代数据审计。

Follow this order; do not skip a gate.

1. **Read the contract and the real source.** Open `/input/case.json` and
   `task.md`; list every required filename and `output_contract` key verbatim.
   Read the actual source (CSV / TSV / Markdown table / PDF table / body text).
   Never infer values from a label or a filename.
2. **Extract the spec and the source excerpt.** Build `spec.json` with
   `case_id`, `chart_type` (`bar` / `line` / `scatter` / `heatmap`), `data`,
   `entities` (one per series, or one per heatmap row, each with `source`),
   `relationships` (`[]` for charts), `data_mapping` (glyph ↔ field ↔ rows),
   `export` (`width_in`, `height_in`, `dpi`), and optional `title`/`xlabel`/
   `ylabel` with units. For bar/line, each series is
   `{"name", "values", "errors", "source"}`; if the table has SD/SE/CI, copy it
   into `errors` (same length as `values`). If the table genuinely has no error
   column, omit `errors` and record "source table has no error data" in the
   result; never invent error bars. For heatmaps, copy `matrix`, `row_labels`,
   `col_labels`. At the same time write `source_material.txt`: the real table
   excerpt (table name, column names, row labels, values) such that every
   `source` string can be located in it verbatim.
3. **`verify_sources` (gate before drawing).**
   `python scripts/verify_sources.py spec.json source_material.txt /app/output`
   writes `source_check.json`. Continue only when `all_anchored` is `true`;
   exit 1 means a missing/`UNSPECIFIED` source or a source that cannot be found
   in the material. `--strict-numbers` additionally gates numeric tokens in
   `panels[].points` (not used by plain charts).
4. **`render_chart` (deterministic rendering).**
   `python scripts/render_chart.py spec.json /app/output`
   writes `figure.svg`, `figure.png`, `figure.pdf`, `provenance.json`. Invalid
   input (empty series, empty matrix, `values`/`categories` length mismatch,
   invalid JSON, missing file) exits 2 and writes no half-finished figure.
5. **`validate_outputs` (inspect actual files).**
   `python scripts/validate_outputs.py spec.json /app/output --kind chart --preflight /app/output/preflight.json`
   writes `preflight.json`. Continue only when `all_pass` is `true` (exit 0);
   exit 1 means a real artifact failed a mechanical check.
6. **`assemble_result` (script-owned status).**
   `python scripts/assemble_result.py spec.json /app/output [--contract contract.json]`
   writes `result.json`. `status` is `complete` only when `all_pass` and
   `all_anchored` are both true; otherwise it is `partial` with `limits`.
   Never hand-edit `result.json`.

```bash
# required order: verify -> render -> validate -> assemble
python scripts/verify_sources.py spec.json source_material.txt /app/output
python scripts/render_chart.py spec.json /app/output
python scripts/validate_outputs.py spec.json /app/output --kind chart \
    --preflight /app/output/preflight.json
python scripts/assemble_result.py spec.json /app/output
```

## Validation

`validate_outputs.py --kind chart` checks the files that actually exist:

- `figure.svg`, `figure.png`, `figure.pdf`, `provenance.json` exist and are non-empty.
- SVG contains at least `len(entities) + (1 if title) + len(used relationship types)`
  editable `<text>` elements (`svg.fonttype="none"`), i.e. labels are not outlined.
- PNG DPI (from `pHYs`) is at least `export.dpi`.
- PNG is structurally complete (signature, chunk lengths, `IEND`); PDF is
  structurally complete (`%PDF` header and trailing `%%EOF`). Truncated files fail.
- Provenance counts equal the spec entity/relationship counts and no entity
  source is `UNSPECIFIED`.
- `source_check.json.all_anchored` must be `true`; this is a **mechanical
  anchoring** check (the source string appears in the provided material), not a
  scientific certification.
- `result.json` must come from `assemble_result.py` and contain `case_id`,
  `status`, `all_pass`, `all_anchored`, real `files`, `counts`, `verification`,
  and `source_anchoring`.

Known limits (do not overclaim): the validator does not re-extract bar heights or
pixel positions from the PNG and compare them to `values`; it does not decide
whether the statistical analysis or significance marks are scientifically valid.
Those remain human/LLM-judge checks. `verify_sources` proves anchoring, not truth.

## Failure modes

| Symptom | Meaning | Action |
|---|---|---|
| `render_chart.py` exit 2, `invalid input: Expecting value` | malformed JSON | fix the JSON; no traceback should be shown |
| exit 2, `series 'X' length N != categories M` | incomplete series | re-read the source row/column, fix `values` or `categories`; never pad with invented values |
| exit 2, `chart has no series` / `heatmap matrix is empty` | nothing extracted | extract at least one series/cell matrix from the real table |
| exit 2, `No such file or directory` | wrong path | fix the path; do not fabricate a spec |
| `verify_sources.py` exit 1 / `all_anchored=false` | missing or unlocatable source | add the real table/field/row reference and the matching excerpt to `source_material.txt` |
| `validate_outputs.py` exit 1, PNG/PDF integrity false | truncated/corrupt export | re-render; never patch binary files by hand |
| `validate_outputs.py` exit 1, DPI too low | wrong `export.dpi` | set the requested DPI and re-render |
| `validate_outputs.py` exit 1, SVG text too few | labels outlined or missing | keep `svg.fonttype="none"`; do not convert text to paths |
| `result.json` status `partial` | preflight or anchoring failed | read `limits`, `verification`, `source_anchoring`; fix upstream and re-run all four steps |
| CJK labels show boxes | no CJK font installed | run `font-discovery` if available; record the limitation; optionally fall back to English labels, never change values |
| `output_contract` absent | official hidden contract not provided | do not invent keys; state this in `limits` and deliver the generic contract fields |
| Office preview requested but `office-renderer` missing | platform tool unavailable | deliver SVG/PNG/PDF; mark the Office branch partial; do not claim a preview |

## Hard constraints

- **Numbers are drawn by the script.** Bar heights, point positions, error-bar
  lengths, and heatmap colours come from `values`/`errors`/`matrix` exactly as
  written; the model must not hand-write SVG coordinates or paths.
- **No mental arithmetic or rounding.** Copy values character-for-character from
  the source table. Do not replace them with remembered or approximate values.
- **Every glyph group has a source.** Each series and each heatmap row carries a
  `source` that can be located in the real source material; `UNSPECIFIED` and
  unlocatable sources are rejected before rendering.
- **`result.json` is script-assembled.** `assemble_result.py` owns `status`;
  never rewrite it optimistically by hand.
- **Do not pass a raster off as a vector.** No embedded bitmaps in the SVG; keep
  editable `<text>`.
- **Scope:** do not select statistical methods or certify significance; if the
  source provides significance marks, copy them verbatim with a source.
- **Submission package:** only UTF-8 text files; SVG/PNG/PDF are runtime
  artifacts and do not go into `skill/`. No formal case outputs, no prepared
  answers, no symlinks.

## Budget

The execution budget is **64 model requests / 900 seconds / 16384 tokens per
response including reasoning**. The four script calls are cheap; spend model
turns on reading the real table, extracting `spec.json` + `source_material.txt`,
and checking `source_check.json`, `preflight.json`, and `result.json`. Save a
partial deliverable early and improve incrementally rather than re-drawing the
same chart repeatedly.

## Minimal call example（示例（synthetic））

This is a synthetic interface example, **not** a formal case result. It shows only
the shape of the input and the four calls.

`spec.json`:
```json
{
  "case_id": "demo_synthetic",
  "chart_type": "bar",
  "title": "示例（synthetic）",
  "xlabel": "treatment",
  "ylabel": "signal (a.u.)",
  "data": {
    "categories": ["control", "treated"],
    "series": [
      {"name": "marker", "values": [1.0, 2.5], "errors": [0.1, 0.2],
       "source": "Table DEMO | marker_mean | control,treated"}
    ]
  },
  "entities": [
    {"id": "series_marker", "label": "marker", "kind": "series",
     "source": "Table DEMO | marker_mean | control,treated"}
  ],
  "relationships": [],
  "data_mapping": [
    {"glyph": "bar_height", "series": "marker", "field": "marker_mean",
     "source": "Table DEMO | marker_mean | control,treated"}
  ],
  "export": {"width_in": 4.0, "height_in": 3.0, "dpi": 300}
}
```

`source_material.txt` must contain the exact line
`Table DEMO | marker_mean | control,treated` plus the two values.

```bash
python scripts/verify_sources.py spec.json source_material.txt ./out
python scripts/render_chart.py spec.json ./out
python scripts/validate_outputs.py spec.json ./out --kind chart --preflight ./out/preflight.json
python scripts/assemble_result.py spec.json ./out
```

Expected (示例（synthetic）, not a formal case): exit codes `0, 0, 0, 0`,
`out/figure.svg|png|pdf`, `out/provenance.json`, `out/source_check.json` with
`all_anchored=true`, `out/preflight.json` with `all_pass=true`, and
`out/result.json` with `"status": "complete"`. 这是旧接口兼容示例；V4 正式运行必须补齐上述 `source_table/source_rows/channel/unit` 字段并走 `run_pipeline_v4.py`。

## 本地 V4 验证

- 原回归 8/8 通过。
- V4 5/5 通过：公开论文质量表正例、六个源单元格与 artist 一致、单值漂移在渲染前拦截、漂移定位到具体绑定、纯图片输入阻止猜数。
- `works_v4/gw150914_mass` 是从公开论文文字转录的真实值案例，不是原论文图数据或组织方正式案例，不代表平台得分。
