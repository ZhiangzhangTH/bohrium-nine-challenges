# 接口与字段（paper-to-academic-ppt）

## 命令行（10 个脚本，均接受 `--help`）

| 脚本 | 调用 | 退出码 |
| --- | --- | --- |
| `extract_pdf.py` | `extract_pdf.py <paper.pdf> <outdir>` | 0 成功；2 打开/解析失败（stderr `[extract_pdf] ERROR: ...`） |
| `inspect_template.py` | `inspect_template.py <template.pptx> <outdir>` | 0 成功（模板不存在时写 `error` 字段仍返回 0）；2 非法输入 |
| `verify_sources.py` | `verify_sources.py <spec.json> <material.txt> <outdir>` | 0 全部锚定；1 有未锚定/`UNSPECIFIED`；2 非法 JSON/缺文件 |
| `build_pptx.py` | `build_pptx.py <spec.json> <outdir>` | 0 成功；2 `spec.slides` 为空或输入非法 |
| `validate_outputs.py` | `validate_outputs.py <spec.json> <outdir> --kind pptx --preflight <path>` | 0 `all_pass`；1 有检查失败；2 非法输入 |
| `assemble_result.py` | `assemble_result.py <spec.json> <outdir> [--contract contract.json]` | 0 成功写出 result.json；2 非法输入 |
| `fig_common.py` | 被 import 的共享库（`pptx_texts` 等） | — |
| `render_schematic.py` / `render_chart.py` / `render_abstract.py` | 同包其他题目的渲染器；本题 Workflow 不走这三条路径 | — |

所有脚本以 UTF-8（可带 BOM）读写 JSON；路径可以是相对或绝对。

## `slidespec.json` 字段

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `case_id` | 是 | 从 `/input/case.json` 原样复制 |
| `title` | 是 | 封面标题（论文原文标题） |
| `n_slides` | 否 | 内容页数（不含封面），仅作记录；实际以 `len(slides)+1` 为准 |
| `output_contract` | 建议 | 从 `case.json` 原样透传到 `result.json` |
| `slides[]` | 是 | 内容页，至少 1 页 |
| `slides[].title` | 是 | 页级主张（陈述句） |
| `slides[].bullets` | 是 | 2–5 条短要点 |
| `slides[].notes` | 建议 | speaker notes；不得复述 bullets |
| `slides[].source` | 是 | `[Page N] <原文行>`，非空、非 `UNSPECIFIED` |

## 产物与字段

### `paper.json`（extract_pdf.py）

```json
{"source": "paper.pdf", "n_pages": 5,
 "pages": [{"page": 1, "text": "...", "n_chars": 812, "n_images": 2}]}
```

`n_images` 只是该页图片对象计数，**不含图号/图注语义**。

### `presentation.pptx`

16:9（13.333 × 7.5 in），空白版式 + 原生文本框；第 1 页封面，第 2 页起内容页；
每页标题 28 pt、正文 18 pt；有 notes 的页写入 `notes_slide`。

### `evidence.json`

```json
{"case_id": "...", "title": "...", "generated_at": "ISO-8601",
 "builder": "build_pptx.py", "n_slides": 6,
 "slides": [{"slide_index": 2, "title": "...", "source": "[Page 2] ...",
             "n_bullets": 3, "has_notes": true}],
 "renderer_available": false}
```

`renderer_available` 由共享构建器固定为 `false`（它不做渲染）；真实渲染状态见
`render_note.json`。

### `source_check.json`（verify_sources.py）

`case_id`、`n_checked`、`n_problems`、`all_anchored`、`problems[]`
（`group/id/problem[/source]`）、`n_numbers`、`numbers_all_anchored`、
`numbers_unanchored[]`（仅 panels 的 points 参与数字锚定）、`strict_numbers`、`note`。

### `preflight.json`（validate_outputs.py --kind pptx）

`case_id`、`kind`、`all_pass`、`checks[]`（`name/pass/required/measured`）。
5 项：pptx 存在、evidence 存在、pptx 可打开且含文本、evidence 页数匹配、
无 `UNSPECIFIED` 页来源。

### `result.json`（assemble_result.py）

`case_id`、`status`（complete/partial）、`all_pass`、`all_anchored`、`files`、
`counts`、`roles`、`layout`、`truncated_panels`、`verification`、
`source_anchoring`、`output_contract`；partial 时多一个 `limits`。

`status` 判定：`preflight.all_pass == true` **且**
`source_check.all_anchored == true` → `complete`，否则 `partial`。
`files` 枚举 9 个固定名字（含 `paper.json`，不含 `slides_text.txt` 与预览文件）。

### `render_note.json`（模型按 Workflow §8 写，非脚本产物）

`renderer_available`（bool）、`renderer_tool`、`preview_pdf`、`preview_png[]`、
`fonts_checked[]`、`issues[]`；不可用时必须有 `reason` 与 `preview_source`。

## `source` 约定

```text
[Page 3] Fig. 3C shows the J-V curves; the heterojunction reached 3.6 mA/cm2.
```

- `[Page N]`：PDF 物理页，1 起；必须与 `source_material.txt` 的前缀一致。
- `<原文行>`：`source_material.txt` 该页的一行，逐字一致（空白可归一化）。
- 图/表号写在原文行里，而不是另起字段；这样 `verify_sources` 的字符串包含检查
  能同时覆盖「页码 + 原文」，图号语义仍由模型核对。
- `verify_sources` 只检查**单条字符串**是否出现在材料中，不会检查一条 source
  是否跨行；不要把两行拼进一个 source。
