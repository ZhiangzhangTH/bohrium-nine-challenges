---
name: paper-to-academic-ppt
description: 把论文 PDF 重组为可演讲、可回溯的学术 PPT：先用平台 pdf-text-tool/ocr-tool（或本地 extract_pdf.py 回退）取得逐页文本，再按 SKILL.md 规则 + 模型抽取「问题→方法→结果→限制→结论」主线与页级主张（每页一个 claim，source 锚定到 [Page N] 与 Fig/Table 号），生成可编辑 pptx（含讲稿备注）、逐页证据映射 evidence.json、来源锚定 source_check.json、机械预检 preflight.json 与脚本组装的 result.json；平台上用 office-renderer 出真实 PDF/PNG 预览。适用于学术会议/组会汇报的论文转页级演示；不负责论文精读结论生成、统计图重绘或写作润色。
---

# 论文转学术 PPT（Paper → Academic PPT，V4）

V4 主入口在旧四步管线之外新增真实视觉与页码硬检查：

```bash
python /skills/weekly-skill/scripts/run_deck_v4.py /app/work/slidespec.json \
    /app/work/source_material.txt /app/output --contract /input/case.json \
    --profile paper --strict-numbers
```

每个内容页必须是 `问题/方法/结果/限制/结论` 五类之一且五类齐全，`source` 含真实物理页码 `[Page N]`，标题为 `角色｜可检验主张`。可选 `visual={path,caption,source}` 使用原生两栏版式：左栏 idx2 放证据要点，右栏 idx4 嵌入图片；保存后重新读取嵌入 blob 的 SHA-256、区域边界与纵横比，写入 `visual_audit.json`。`source_inventory` 的每项也逐字回查。页码必须来自真实 PDF，不得按章节顺序猜。旧 `build_pptx.py` 仅用于兼容回归。

赛题 ID：`ppt-c7b80f0d`（V3 / 0.3.0）

论文是连续叙述，PPT 是页级离散表达。本 Skill 做的是**结构重写**，不是把段落
按顺序切块：先把论文压成一条主线（研究问题 → 方法 → 关键证据 → 结论 → 限制），
再把主线切成「一页一个主张」的页序；每页的主张必须挂到论文的某一页、某一图/
表或某段原文上，讲稿备注只讲页面没写的东西（过渡、强调、被问到时补什么证据）。

产物：**可编辑** `.pptx`（原生文本框 + speaker notes）、`evidence.json`（逐页
证据映射）、`slides_text.txt`（逐页文本，供快速核对）、`source_check.json`
（来源锚定）、`preflight.json`（机械预检）、`result.json`（脚本组装，禁止手填）。
平台上另用 `office-renderer` 生成真实 `presentation_preview.pdf` / `.png` 预览。

适用：期刊论文、预印本、会议论文 → 学术汇报 PPT（组会、答辩预讲、会议 talk）。
不适用：论文精读结论的生产、统计图重新绘图与美化、海报版式、写作润色。

## Workflow

官方运行契约：输入 `/input/case.json` 与 `/input/task.md`；中间件写 `/app/work`；
最终交付写 `/app/output`（含 `result.json`）。按顺序执行，任一步失败先停下排查，
不要带病继续，也不要把 partial 写成 complete。

### 1. 读真实输入（不按标签猜内容）

- 读 `/input/case.json` 与 `/input/task.md`。从 `case.json` 取 `case_id`、论文
  PDF 的真实路径（常见键：`materials` / `paper` / `input_files`；按实际结构读，
  不要假定键名）、页数/时长/页数上限、模板或起始 deck 路径（若有）、以及
  `output_contract`。
- 打开真实 PDF。记录文件名、页数、SHA-256，写入 `/app/work/input_manifest.json`。
- **原样复制** `case_id` 与 `output_contract` 到 `slidespec.json`：`case.json` 里
  有什么键就复制什么键，不新增、不改名、不臆造字段（官方 `output_contract` 的
  具体字段未公开）。
- 若 `case.json` 给了模板（`template.pptx` / `.potx`）或起始 deck，先运行
  `python scripts/inspect_template.py <template> /app/work`，读
  `template_info.json` 的 masters/layouts/placeholders 再决定版式；不要凭封面
  猜占位符。

### 2. 抽取论文文本（平台工具优先，脚本回退）

平台 `environment/resources.yaml` 在运行期提供 `pdf-text-tool`、`ocr-tool`、
`pdf-render-tool`、`office-renderer`、`font-discovery`（见 `challenge.json.resources`）。
按下列优先级抽取，并把实际使用的工具写进 `/app/work/extract_note.json`：

1. **有文本层的 PDF**：优先调用平台 `pdf-text-tool`，按页取文本（页号必须保留）。
2. **扫描版 / 文本层为空**：调用 `ocr-tool` 逐页 OCR；OCR 结果必须标明
   `ocr=true` 与置信度/语言，页码仍以 PDF 物理页为准。
3. **平台工具不可用**：回退到本地确定性抽取

   ```bash
   python scripts/extract_pdf.py /app/work/paper.pdf /app/work
   ```

   产出 `/app/work/paper.json`：
   `{source, n_pages, pages:[{page, text, n_chars, n_images}]}`。

4. **彻底无法解析**（加密、损坏、0 字符）：不要编造内容。把
   `status=partial`、`limits=["paper text unavailable: <原因>"]` 写清楚后停止，
   或要求用户提供可检索文本层的 PDF。

> **如实声明 1**：`extract_pdf.py`（以及平台的 `pdf-text-tool`）只做**机械文本
> 抽取**——逐页 text、字符数、图片计数与 xref，**不**做摘要、不识别
> 「这是 Fig. 3」的语义、不判断主线。**「论文 → 主线 → 页级主张」由本 SKILL.md
> 的规则 + 模型完成**，脚本不替代这一步。图片 bbox 计数只能提示该页有图，
> 图号与图注必须由模型在原文中核对。

### 3. 提主线 + 页级主张（规则 + 模型，非脚本自动）

从 `paper.json` 逐页读，按下面四问压出主线，写成 `/app/work/mainline.json`
（模型产出，供复核）：

- **研究问题**：motivation / gap / hypothesis 各一句，指出论文自己承认的空白。
- **方法**：数据来源、样本量、实验/计算设计、关键指标与对照。
- **结果**：按「主张 → 支撑图表 → 数字/单位」三元组列，主结论与支撑细节分层。
- **限制**：作者自述的限制 + 从证据范围能看出的边界（不外推）。

然后把主线切成 4–10 个内容页（不含封面；若 `case.json` 给了页数上限，取上限）。
每页写成一个 `slides[]` 元素：

| 字段 | 要求 |
| --- | --- |
| `title` | 一句话**页级主张**（可被反驳的陈述），不是章节名（不要写「方法」） |
| `bullets` | 2–5 条短要点，每条 ≤ 约 40 字；只放支撑该主张的证据/数字 |
| `notes` | 讲稿：过渡句、强调点、预判提问与补充证据；**不得复述 bullet 原文** |
| `source` | `[Page N] <source_material.txt 中该页的一行原文>`；优先选含 `Fig X` / `Table Y` 的行 |

页序规则（叙事骨架，不是论文目录）：

1. 问题页：为什么值得听（gap + 代价）。
2. 方法页：只讲听众理解结果所必需的设计与指标，参数细节留给备份页。
3. 结果页 1..k：每页一个主张，按「证据强度」排序，不按论文小节顺序。
4. 结论页：把结果收束成一句可带走的结论。
5. 限制/边界页：作者限制 + 不能外推的地方（可与结论同页，但不得省略）。

数值一律从原文抄录，单位、图号、表号、方法名保持原样；**原文没有的数字写
「未报告」，不补、不算、不四舍五入到好看**。示意图/机理图不得当作实验数据页
展示，若引用示意图，title 必须写明「示意」。

### 4. 写 `slidespec.json` 与 `source_material.txt`（均在 `/app/work`）

`slidespec.json`：

```json
{
  "case_id": "<从 /input/case.json 原样复制>",
  "title": "论文标题（封面用，原文标题）",
  "n_slides": 6,
  "output_contract": {"kind": "pptx", "files": ["presentation.pptx", "evidence.json"]},
  "slides": [
    {"title": "页级主张（不是章节名）",
     "bullets": ["支撑要点 1", "支撑要点 2"],
     "notes": "讲稿：过渡、强调、预判提问",
     "source": "[Page 3] Fig. 3C shows ... (2.1-fold, p<0.01)."}
  ]
}
```

`source_material.txt` 由 `paper.json` 逐页逐行生成，**每行前缀 `[Page N] `**：

```text
[Page 1] <论文标题>
[Page 1] Abstract: ...
[Page 2] Fig. 1A contrasts ...
[Page 3] Table 1 lists ...
```

生成规则：只保留非空行；行内空白保留原样；页码用 PDF 物理页（1 起）。
`source` 必须是其中某一行的**字面片段**（可去掉行首 `[Page N] ` 之外的部分，
但保留页码前缀），这样同时满足「页码定位 + 图表号定位 + 可机械回查」。

### 5. 来源锚定：`verify_sources.py`

```bash
python scripts/verify_sources.py /app/work/slidespec.json /app/work/source_material.txt /app/work
```

- 逐个检查 `slides[].source`：非空、非 `UNSPECIFIED`，且（归一化空白后）能在
  `source_material.txt` 中找到。
- 产出 `/app/work/source_check.json`；退出码 0 且 `all_anchored == true` 才继续。
- 该检查是**机械锚定**，不认证科学正确性，也不校验「Fig. 3 是否真的支撑这句话」；
  后者由第 3 步的规则 + 人工/模型复核负责。

### 6. 生成可编辑 PPTX 与证据映射：`build_pptx.py`

```bash
python scripts/build_pptx.py /app/work/slidespec.json /app/output
```

产出：

- `presentation.pptx`：16:9，第 1 页封面（`title`），第 2 页起为内容页；
  每页原生文本框（可在 PowerPoint 里逐字编辑）、项目符号、speaker notes。
- `evidence.json`：逐页 `slide_index / title / source / n_bullets / has_notes`；
  `slide_index` 从 2 开始（1 是封面）。
- `slides_text.txt`：逐页文本 dump，供快速核对页面文字。

### 7. 机械预检：`validate_outputs.py --kind pptx`

```bash
python scripts/validate_outputs.py /app/work/slidespec.json /app/output \
    --kind pptx --preflight /app/output/preflight.json
```

检查真实文件（共 5 项）：`presentation.pptx` 存在、`evidence.json` 存在、
pptx 能被 python-pptx 重新打开且含文本、`evidence.n_slides == len(slides)+1`、
无 `UNSPECIFIED` 页来源。退出码 0 且 `preflight.json.all_pass == true` 才继续。
这一步**不是**渲染：它证明文件结构可打开，不证明版面不溢出、字体不丢。

### 8. 真实渲染预览（平台 `office-renderer`）

官方要求「Editable Office/slide/diagram outputs should also have real rendered
PDF/PNG previews」。运行期若 `office-renderer` 可用：

1. 调 `office-renderer` 把 `/app/output/presentation.pptx` 转成
   `/app/output/presentation_preview.pdf`，再逐页转 PNG（至少封面 + 每页一张，
   命名 `presentation_preview_p01.png` …）。
2. 用 `pdf-render-tool` 渲染预览 PDF 的页面图，人工检查：文字溢出、字号过小、
   项目符号丢失、图片错位、字体被替换。
3. 用 `font-discovery` 查可用 CJK 字体；若模板指定字体缺失，在
   `render_note.json` 记录回退字体，并提示换机打开的风险。
4. 把工具名、命令、产物路径、检查结论写入 `/app/output/render_note.json`：

```json
{"renderer_available": true, "renderer_tool": "office-renderer",
 "preview_pdf": "presentation_preview.pdf", "preview_png": ["presentation_preview_p01.png"],
 "fonts_checked": ["Noto Sans CJK SC"], "issues": []}
```

**本地/容器没有 `office-renderer` 时**：写
`{"renderer_available": false, "renderer_tool": null, "reason": "office-renderer not present", "preview_source": "none; structural preflight only"}`
并明确告诉用户「未生成真实渲染预览」。**不得**声称已渲染，也不得把
`validate_outputs` 的结构检查说成渲染结果。

> **如实声明 2**：共享构建器 `build_pptx.py` 会在 `evidence.json` 里硬编码
> `renderer_available: false`（它只做结构校验）。平台渲染成功后，
> `evidence.json` 的该字段**不会**自动变 true；真实渲染状态以
> `/app/output/render_note.json` 为准，两者不一致时以 `render_note.json` 为准
> 并在交付说明中写清。

### 9. 组装结果：`assemble_result.py` → `result.json`

```bash
cp /app/work/source_check.json /app/output/source_check.json
python scripts/assemble_result.py /app/work/slidespec.json /app/output
```

`result.json` 必须由脚本生成，**禁止手填**。它读取实际的 `preflight.json` 与
`source_check.json`，输出 `case_id`、`status`（complete / partial）、`all_pass`、
`all_anchored`、`files`、`counts`、`verification`、`source_anchoring`、
`output_contract`；partial 时附 `limits`。只有 `all_pass && all_anchored` 才是
`complete`。检查：正向案例 `status == "complete"`，异常案例 `status == "partial"`
且 `limits` 说明原因。

> 共享脚本的 `files` 字典枚举 9 个固定文件名，其中**不含 `slides_text.txt` 与
> 预览文件**；它们仍在 `/app/output` 真实存在，交付说明里要单独列出，不能因为
> `files` 没列就删掉。

### 10. 交付前自检

- `result.json` 的 `case_id` 与 `/input/case.json` 一致；`output_contract` 为原样透传。
- `files` 列出的每个文件都存在且非空；`slides_text.txt`、`render_note.json`
  与预览文件单独核对。
- 打开 `presentation.pptx` 抽查 2–3 页：标题是主张、bullet 不是段落、notes 不复述
  bullet、没有 `UNSPECIFIED`。
- 逐页把 `evidence.json.source` 与论文对照：页码、图号/表号、数字、单位、方法名
  是否一致；示意图是否被标为示意。
- 失败/缺失/不确定分别写清：`status=partial`、`limits`、哪些 source 未锚定、
  哪个预览未生成。

## Validation

机械检查（脚本，可复跑）：

1. `verify_sources.py` 退出 0；`source_check.json.all_anchored == true`，
   `n_problems == 0`。
2. `build_pptx.py` 退出 0；`presentation.pptx`、`evidence.json`、
   `slides_text.txt` 三件存在且非空。
3. `validate_outputs.py --kind pptx` 退出 0；`preflight.json.all_pass == true`
   且 5 项检查全部 pass（pptx 可打开、含文本、页数匹配、无 UNSPECIFIED）。
4. `evidence.json.slide_index` 为 2..N+1 连续整数，`n_slides == len(slides)+1`；
   每个内容页 `has_notes == true`（官方要求讲稿/备注）。
5. `assemble_result.py` 退出 0；`result.json.status == "complete"`，
   `verification` 与 `source_anchoring` 与实际文件一致。
6. 平台渲染（若 `office-renderer` 可用）：`render_note.json.renderer_available == true`，
   预览 PDF/PNG 存在且非空；否则必须为 `false` 并写明原因。

人工/科学复核（脚本不能代替）：

7. 主线与论文贡献一致：结论页的主张是论文自己的结论，不是摘要句的复述；
   页序能讲通（问题 → 方法 → 证据 → 结论 → 限制）。
8. 每页 source 指向的图表/段落**真的支撑**该页 title；图号表号与正文引用对得上
   （脚本只查字符串包含与页码前缀，不查语义）。
9. 数字、单位、方法名与原文逐字一致；没有把示意图当实验数据；没有把他人结果
   写成本文结果；没有原文外的推断数字。
10. 版面：标题不超两行、bullet 不溢出文本框、正文字号 ≥ 18 pt（16:9）、
    模板的页脚/配色未被覆盖（若给了模板）。

已知限制（必须如实告知用户）：

- `extract_pdf.py` 不识别图表语义与图注归属；图号错位只能靠模型核对原文。
- `build_pptx.py` 用空白版式 + 文本框，**不继承**给定模板的母版/占位符；若
  `case.json` 明确要求模板占位符，需按 `inspect_template.py` 的布局信息另排，
  或在交付说明中写明「未套用模板母版」。
- 无 `office-renderer` 时没有真实渲染，无法发现溢出/字体替换；`preflight` 只证明
  文件结构可打开。
- `evidence.json.renderer_available` 由共享脚本固定为 false，见 Workflow §8。

## Failure modes

| 症状 | 动作 |
| --- | --- |
| 输入 JSON 格式错误：脚本 stderr `ERROR: invalid input: Expecting value ...`，退出码 **2**，无 traceback | `python -m json.tool slidespec.json` 定位行列；修引号/逗号/编码（UTF-8，可带 BOM），不要改脚本 |
| `build_pptx` 报 `spec.slides is empty; nothing to build`，退出码 **2**，且不产出 pptx | 至少补 1 个内容页；空 deck 不允许当成功交付 |
| `verify_sources` 退出 1，problem=`missing/UNSPECIFIED source` | 为该页补一个**原文真实存在**的 source；找不到依据就删掉该页主张，不编造 |
| `verify_sources` 退出 1，problem=`source not found in material` | source 与 `source_material.txt` 不是字面一致（空格/连字符/转写差异）；改成原文连续片段，或修正材料文件 |
| `source_material.txt` 为空 / 页面 text 为空 | 扫描版无文本层：改用 `ocr-tool`；OCR 也不可用则 `status=partial`，说明「论文文本不可解析」 |
| `preflight` 的 `no UNSPECIFIED slide source` 失败 | evidence 中有空/UNSPECIFIED source；修 spec 后重跑 build → validate → assemble |
| `preflight` 的 `pptx opens and contains slide text` 失败 | pptx 被截断/写坏：重跑 build；仍失败检查磁盘与 python-pptx 版本 |
| `preflight` 的 `evidence slide count matches spec` 失败 | `slidespec.json` 在 build 后被改过；重新 build → validate |
| `assemble_result` 得到 `status=partial` 但本应 complete | 读 `verification` 找失败项、`source_anchoring.problems` 找未锚定来源；修复后按 5→9 顺序重跑，不要手改 result.json |
| 模板占位符不足 / 版式对不上 | 先 `inspect_template.py` 看 masters/layouts/placeholders；占位符不够时用文本框补位并在 `render_note.json` 记 `template_adapted=false` 与原因 |
| `office-renderer` 不可用 | `render_note.json` 写 `renderer_available=false`；只用 `preflight` 的结构结论，明确说「未渲染预览」 |
| 字体缺失 / 换机打开字体被替换 | `font-discovery` 查可用字体；优先用模板指定字体，其次 Noto Sans CJK SC / Source Han Sans SC；把回退字体写进 `render_note.json` |
| PDF 加密打不开 | 不要尝试破解；`status=partial`，`limits=["encrypted PDF: <path>"]`，要求提供解密版 |
| 页数超限 | 按 `case.json` 的页数上限压缩：合并支撑性结果页、把细节移到 notes，不删限制页 |
| 图表编号错位（讲到第 3 页却引不存在的图） | 回到 `paper.json` 找到含 `Fig X`/`Table Y` 的原文行，改正 source 与 bullet 中的编号；`verify_sources` 不会发现语义错位 |
| 输出目录混入上一案例产物 | 每个 case 用独立目录；重跑前清空本次要覆盖的 6 个交付物 + 预览，避免串案 |

## Hard constraints

- **一页一个主张**：`title` 必须是可被反驳的陈述句；不得用「背景」「方法」「结果」
  这类章节名当标题；不得把论文段落整段粘进 bullet。
- **不编造**：页面上的数字、单位、百分比、p 值、样本量、方法名、图号表号必须
  来自论文原文；原文没有就写「未报告」，不估算、不换算、不补全。
- **每页可回溯**：每页 `source` 非空、非 `UNSPECIFIED`，含 `[Page N]` 页码前缀，
  且优先含 `Fig X` / `Table Y`；`source_check.json` 与 `evidence.json` 双重记录。
- **备注不复述页面**：`notes` 写过渡、强调与预判提问；不得逐字重复 bullets。
- **result.json 只能由 `assemble_result.py` 生成**，禁止手填或事后改 `status`。
- **渲染诚实**：没有 `office-renderer` 就写 `renderer_available=false`；
  不得把结构 preflight 说成渲染，不得伪造预览文件。
- **不提交预制答案**：本 Skill 不包含正式案例的幻灯片或结果；示例仅为
  SKILL.md 内联的 synthetic 片段。
- **只写指定目录**：中间件写 `/app/work`，交付写 `/app/output`；不覆盖输入 PDF、
  不改共享脚本。
- **确定性**：同一 `slidespec.json` 必须产生同一结构 pptx（python-pptx 无随机性）；
  `evidence.json` 只多一个生成时间戳。
- **包体约束**：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink。
- **预算内运行**：64 次模型请求 / 900 秒；超预算先落盘 partial，不用追加远程调用
  绕过预算。

## Budget

单次运行预算：**64 次模型请求 / 900 秒 / 单次响应 16384 token（含推理）**。

- 脚本侧为纯本地计算（PyMuPDF + python-pptx），5–8 页 slidespec 的
  verify + build + validate + assemble 典型 < 5 s；`extract_pdf` 随 PDF 页数线性增长。
- 模型请求主要花在「读论文 → 主线 → 页级主张 → source 核对」；建议先写
  `/app/work/mainline.json` 与 `slidespec.json` 落盘，再批量核对，避免反复重读全文。
- 超预算时的优先级：`slidespec.json` + `source_material.txt` + `presentation.pptx`
  先落盘，再补 `preflight.json` / `source_check.json` / `result.json` / 预览。
- 输出体积：`presentation.pptx` 典型 40–100 KB；JSON/文本各几 KB。
- 依赖：Python ≥ 3.9；`pymupdf`（`import fitz`）、`python-pptx` ≥ 1.0；
  10 个脚本需同目录（`fig_common.py` 被 build/validate 导入）。

## 最小调用示例

> **示例（synthetic，非正式案例结果）**：以下文字、页码与数字是为说明接口而编造的
> 合成数据，不是任何官方案例的答案，也不代表正式评分结果。

`/app/work/slidespec.json`（合成，2 个内容页）：

```json
{
  "case_id": "synthetic-demo",
  "title": "Synthetic paper: catalyst A improves conversion",
  "n_slides": 3,
  "output_contract": {"kind": "pptx", "files": ["presentation.pptx", "evidence.json"]},
  "slides": [
    {"title": "Catalyst A doubles the conversion of substrate X",
     "bullets": ["Conversion rose from 32% to 64%", "Conditions: 80 C, 2 h"],
     "notes": "过渡：先给结论，再解释对照设置；被问到时补充 Table 1 的批次差异。",
     "source": "[Page 2] Table 1: catalyst A reached 64% conversion versus 32% for the blank."},
    {"title": "The gain comes from surface area, not from a new phase",
     "bullets": ["BET area increased 2.4-fold", "XRD shows no new phase"],
     "notes": "强调对照：比表面积是主因；预判提问是为何排除相变。",
     "source": "[Page 3] Fig. 2B shows a 2.4-fold BET increase with unchanged XRD patterns."}
  ]
}
```

`/app/work/source_material.txt`（合成）：

```text
[Page 1] Synthetic paper: catalyst A improves conversion
[Page 2] Table 1: catalyst A reached 64% conversion versus 32% for the blank.
[Page 3] Fig. 2B shows a 2.4-fold BET increase with unchanged XRD patterns.
```

调用：

```bash
python /skills/weekly-skill/scripts/verify_sources.py /app/work/slidespec.json /app/work/source_material.txt /app/work
python /skills/weekly-skill/scripts/build_pptx.py /app/work/slidespec.json /app/output
python /skills/weekly-skill/scripts/validate_outputs.py /app/work/slidespec.json /app/output --kind pptx --preflight /app/output/preflight.json
cp /app/work/source_check.json /app/output/source_check.json
python /skills/weekly-skill/scripts/assemble_result.py /app/work/slidespec.json /app/output
```

示意输出（节选，合成示例）：

```json
{
  "case_id": "synthetic-demo",
  "status": "complete",
  "all_pass": true,
  "all_anchored": true,
  "files": {"presentation.pptx": "presentation.pptx", "evidence.json": "evidence.json",
            "preflight.json": "preflight.json", "source_check.json": "source_check.json"},
  "counts": {"n_slides": 3}
}
```

完整的 CLI、退出码与字段说明见 `references/interface.md`；平台工具
（`pdf-text-tool` / `ocr-tool` / `office-renderer` / `font-discovery`）的调用与
缺失处置见 `references/tool_adapters.md`；依赖与版本见 `references/environment.md`。

## 本地 V4 验证

旧回归 11/11（107 断言）通过；V4 6/6 通过。AlphaFold 3 公开论文案例为 6 页（含封面），Fig. 1/Fig. 2 嵌入字节与纵横比均通过，WPS 导出 6 页 PDF/PNG；曾据此发现并修正两栏正文/标题重叠与双项目符号。公开材料不是组织方隐藏案例，不代表平台得分。
