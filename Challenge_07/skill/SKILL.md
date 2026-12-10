---
name: academic-ppt
description: 把论文/研究材料组织成可编辑、可追溯的原生 PPTX 学术汇报稿。固定管线 verify_sources（页级来源锚定）→ build_pptx（原生 pptx + evidence.json + slides_text.txt）→ validate_outputs（机械 preflight）→ assemble_result（result.json）；运行期用 office-renderer 生成真实 PDF/PNG 预览，本地无渲染器时 renderer_available=false 且不声称已渲染。适用于组会/开题/中期/答辩/项目评审的页级主张规划、演讲备注、证据映射与导出复核。
---

# 学术 PPT 生成与编辑（ppt-6ad93034，V4）

V4 对“已有 deck 的指定页改写”提供独立编辑管线，不再用新建 deck 冒充编辑：

```bash
python /skills/weekly-skill/scripts/run_edit_v4.py /app/work/editspec.json \
    /app/work/source_material.txt /app/output --contract /input/case.json --strict-numbers
```

`editspec.input_deck` 指向真实输入稿，`slides[]` 每项包含 `slide_index/title/bullets/notes/source/change_reason`，只需写要修改的字段。编辑器保留 shape 几何与首段/首 run 格式，输出 `edit_trace.json` 和 `deck_fidelity.json`：未请求页面的 slide XML/rels 必须 canonical 哈希一致，theme/master/layout/media 必须保持，所有页面 shape 几何必须一致。任何未请求的页面变化都会失败。新建 deck 仍走原四步管线。

把一份论文/研究材料变成**可打开、可编辑、可复核**的原生 `.pptx` 学术汇报稿：
先写「页级叙事 + 证据」的结构化规格 `slidespec.json`，每个 slide 绑定材料定位；
再由脚本确定性地构建原生文本框 PPTX、导出页级证据映射、过机械校验、汇总 `result.json`；
最后用平台 `office-renderer` 渲染真实 PDF/PNG 预览，核对版式、字体与裁切。

- **适用**：单篇论文/技术报告 → 组会、开题、中期、答辩、项目评审的 5–12 页汇报稿；已有稿的指定页改写；按受众压缩/换语言（改 spec 重跑）。
- **不适用**：论文精读与文献综述、数据可视化算法本身、写作润色、PPT 软件/模板设计本身。
- **核心主张**：页面漂亮不算完成；**每页一个主张、每个数字回到材料、每页有定位、别人能打开并复跑**才算完成。
- **产物不是截图**：`presentation.pptx` 是原生可编辑文本框 + 演讲者备注；数字由 spec 逐字渲染，模型不手敲进 XML。

## 输入与输出

| 方向 | 内容 |
|---|---|
| 输入 | `case.json`（`case_id`、页数/受众/时长约束、`output_contract`）；论文材料（PDF 或文本）；模板（若有） |
| 中间产物 | `paper.json`（PDF 页级文本，可选）、`source_material.txt`（事实 + SOURCE INDEX + KEY NUMBERS）、`slidespec.json`（页级规格） |
| 交付产物 | `presentation.pptx`（原生可编辑）、`evidence.json`（页级证据）、`slides_text.txt`（正文速览，不含备注）、`preflight.json`、`source_check.json`、`result.json` |
| 渲染产物 | `presentation.pdf` + `preview/slide-XX.png` + `render_check.json`（office-renderer；本地缺失则不产出并如实标注） |

## Workflow

固定四步脚本链，**任何一步退出码非 0 就停下来定位原因**，不要带着错误继续：

```text
verify_sources.py  →  build_pptx.py  →  validate_outputs.py  →  assemble_result.py
   (来源锚定)          (原生 pptx+证据)      (机械 preflight)        (result.json)
```

### 0. 输入准备（PDF 可选）

- 输入是 PDF 时先抽页级文本，供证据定位引用页码：
  `python skill/scripts/extract_pdf.py paper.pdf work\` → `paper.json`（`n_pages`、每页 `text`/`n_images`）。
- 把抽取后的事实、关键数字、定位写入 `work\source_material.txt`（结构见 `references/slide_grammar.md` §6）：
  - **事实摘录**：按章节列「问题 / 方法 / 结果 / 限制」，数字用材料原样 token；
  - **SOURCE INDEX**：每行一条定位字符串（章节号、表号、图号或 `p.N`），供 `verify_sources.py` 逐字锚定；
  - **KEY NUMBERS**：slides 中会出现的数字 token 清单，供数字回查。
- 有模板时先看结构（只诊断，不自动套用）：
  `python skill/scripts/inspect_template.py template.pptx work\` → `template_info.json`（母版/版式/占位符）。

### 1. 设计页级骨架 → 写 slidespec.json

按 `references/slide_grammar.md` 的页序写 spec：封面 1 页 + 内容页；**每页一个角色**
（`问题 / 方法 / 结果 / 限制 / 结论`），角色写进标题前缀 `角色｜主张`；每页 3–5 条、单条 ≤ 42 汉字；
`notes` 写讲解口径（60–160 字），与正文分离。字段契约见下节。

### 2. verify_sources —— 页级来源锚定

```powershell
python skill/scripts/verify_sources.py work\slidespec.json work\source_material.txt work\
```

- 逐 slide 检查 `source` 非空、非 `UNSPECIFIED`，且（去空白后）是材料文本的连续子串。
- 产出 `source_check.json`：`n_checked` / `n_problems` / `all_anchored` / `problems`。
- 退出码 `0` 全部锚定；`1` 锚定失败；`2` 输入非法（坏 JSON/缺文件）。
- **数字回查（PPTX 专用，必做）**：共享脚本只对 `panels[].points` 做数字锚定，PPTX 的数字在
  `slides[].bullets`，因此必须用下面这条命令把每个数字 token 逐字回查材料（或逐条人工对照 `KEY NUMBERS`）：

  ```powershell
  python -c "import json,re,sys; s=json.load(open(r'work\slidespec.json',encoding='utf-8-sig')); m=re.sub(r'\s+','',open(r'work\source_material.txt',encoding='utf-8').read()); bad=[(sl['title'],n) for sl in s['slides'] for t in [sl['title']]+sl['bullets']+[sl.get('notes','')] for n in re.findall(r'\d+(?:\.\d+)?',t) if n not in m]; print('unanchored numbers:',bad); sys.exit(1 if bad else 0)"
  ```

  退出码 0 才能进入构建；非 0 时把该数字改回材料原样 token，或删掉该 claim。

### 3. build_pptx —— 构建原生可编辑稿

```powershell
python skill/scripts/build_pptx.py work\slidespec.json work\
```

- 产出：`presentation.pptx`（13.333×7.5 in，16:9，原生文本框；封面 + 内容页；`notes` 写入演讲者备注）、
  `evidence.json`（页级 `slide_index/title/source/n_bullets/has_notes`）、`slides_text.txt`（只含页面正文）。
- 退出码 `0` 成功；`2` 规格错误（`slides` 为空、坏 JSON、缺文件）。
- **渲染预览（平台侧，office-renderer）**：构建后用平台 `office-renderer` 把 `presentation.pptx`
  转成 `presentation.pdf` + 逐页 PNG，写 `render_check.json`（`renderer_available`、`pdf`、`previews`、`n_slides`）。
  本地无 `office-renderer` 时，可用仓库 `local_tools/render_preview.ps1`（PowerPoint COM，真实导出）。
  该脚本**不随 Skill 包上传**（平台预检拒绝 `.ps1` 资源），沙箱内不会执行；
  两者都不可用时 **不渲染、不声称已渲染**，`renderer_available=false` 并写入 `result.json.limits`。
  详见 `references/platform_tools.md`。

### 4. validate_outputs —— 机械 preflight

```powershell
python skill/scripts/validate_outputs.py work\slidespec.json work\ --kind pptx --preflight work\preflight.json
```

- 检查（全部读**实际文件**）：`presentation.pptx`/`evidence.json` 存在且非空；
  python-pptx 能重新打开并抽到文本；`evidence.n_slides == len(slides)+1`；`evidence` 覆盖每页；无 `UNSPECIFIED` 来源。
- 退出码 `0` 全过；`1` 任一项失败（例如 pptx 被截断）；`2` 输入非法。

### 5. assemble_result —— 集中组装 result.json

```powershell
python skill/scripts/assemble_result.py work\slidespec.json work\
```

- 读取真实 `preflight.json` 与 `source_check.json` 决定 `status`：
  `complete`（`all_pass && all_anchored`）否则 `partial`（附 `limits`）。
- `files` 只列真实存在的产物；`verification` 来自 preflight；`source_anchoring` 来自 source_check；
  `output_contract` 从 spec 原样透传。**禁止手写 result.json。**

### 6. 交付与落盘（Harbor 约定）

- 输入 `/input/case.json` + `task.md`；中间工作 `/app/work/<case_id>/`；最终产物复制到 `/app/output/`。
- 交付：`presentation.pptx`、`presentation.pdf`（渲染成功时）、`preview/`、`evidence.json`、`slides_text.txt`、
  `source_check.json`、`preflight.json`、`render_check.json`、`result.json`，以及可回退的 `slidespec.v1.json`。
- 任何一步失败：保留已生成产物 + `failure.json`（rc + stderr），`result.json` 如实写 `partial` + `limits`；
  不用占位页、假图或手写 JSON 冒充完成。

## 数据契约（slidespec.json）

```json
{
  "case_id": "demo_synthetic",
  "title": "示例（synthetic）：两页最小 deck",
  "n_slides": 3,
  "audience": "合成示例（不代表真实受众）",
  "duration_min": 5,
  "version": {"spec": "v1", "edited_slide": null, "change_reason": null},
  "slides": [
    {
      "role": "问题",
      "title": "问题｜误差还能再降吗？",
      "bullets": ["示例任务在 3 个数据集上评估", "基线误差 10.0%"],
      "notes": "合成示例：只说明接口，不代表真实研究结论。",
      "source": "demo paper, Abstract"
    }
  ],
  "output_contract": {"editable": "presentation.pptx", "preview": ["presentation.pdf"]}
}
```

- `n_slides = len(slides) + 1`（封面单独计 1 页）；`slides` 不得为空。
- `role` 只用 `问题/方法/结果/限制/结论`；`title` 必须以 `role｜` 开头。
- `source` 必须逐字等于 `source_material.txt` 的 SOURCE INDEX 某行。
- `version` 由调用方维护（`v1` 原稿 → 编辑时写 `edited_slide`/`change_reason`），脚本原样透传。
- `output_contract` 原样透传到 `result.json`，不得改字段名。

## Validation

机械校验分四层；前三层由脚本产出证据，第四层是页面语义与数字的逐页核对：

| 层 | 检查 | 证据 | 失败含义 |
|---|---|---|---|
| 1 来源 | 每 slide `source` 非空且是材料连续子串 | `source_check.json.all_anchored` | 有 claim 没有出处 |
| 2 数字 | slide 的每个数字 token 逐字出现在材料 | 上方「数字回查」命令 rc=0；`tests/run_tests.py::numbers_in_material` | 数字被改写/取整/编造 |
| 3 结构 | pptx 可重开、有文本；evidence 页数=spec+1、覆盖每页、无 UNSPECIFIED | `preflight.json.all_pass` | 文件损坏或证据漏页 |
| 4 页面 | 每页角色前缀、3–5 条、单条 ≤42 字；备注与正文分离；页序 问题→方法→结果→限制→结论 | `tests/run_tests.py` 逐页断言 | 叙事或密度不合格 |

补充规则：

- **备注分离**：`slides_text.txt` 由 `fig_common.pptx_texts()` 导出，只含 shape 正文，不含 notes；
  备注必须能在 pptx 的 `notes_slide` 中读到，且不得等于 bullets 的拼接。
- **版本编辑**：v2 相对 v1 只允许目标页变化；重跑必须确定性（同 spec 两次构建的 `slides_text.txt` 字节一致）；
  旧页内容不得残留（覆盖式重建）。
- **渲染**：`render_check.json.renderer_available == true` 且 PDF 页数 = deck 页数时，才算「有真实预览」；
  `evidence.json.renderer_available` 是构建器能力标志（恒 false），**不作为渲染结论**。
- **机械校验不判科学正确性**：preflight/source_check 通过只证明「文件在、文字可编辑、来源可锚定、结构完整」，
  不证明结论正确；科学正确性由逐页人工核对与案例级断言负责。

## Failure modes

| 现象 | 根因 | 处理 |
|---|---|---|
| `spec.slides is empty`（rc=2） | 没有可构建的页 | 回到页序设计；至少 1 页内容页 |
| 坏 JSON（rc=2，无 traceback） | 手写 spec 截断/逗号错误 | 修 JSON；脚本只打印 `invalid input` |
| `source not found in material`（rc=1） | source 是概述/凭印象写的章节 | 回材料找原句；找不到就删该 claim |
| `missing/UNSPECIFIED source`（rc=1） | 漏填 source | 补 SOURCE INDEX 中的一条 |
| 数字回查非 0 | 取整、换算、抄错小数位 | 从 KEY NUMBERS 复制原 token；不改材料迁就页面 |
| `pptx opens and contains slide text` 失败（rc=1） | pptx 截断/写盘中断/被占用 | 重新构建；不要把半截文件当成品 |
| `evidence slide count matches spec` 失败 | 构建后改了 spec 未重建 | 重跑 build → validate → assemble |
| 页面文字溢出文本框 | 条数/字数超预算 | 压到 ≤5 条、≤42 字；拆页；渲染后目视复核 |
| 导出后字体被替换/方框 | 渲染端缺中文字体 | 用 `font-discovery` 确认；在 `render_check.json` 记录字体；`limits` 写明 |
| 改一页后其他页变了 | 改了共享字段或重排 slides | 只改目标页；保留 `slidespec.v1.json` 回退 |
| 图表位置空白 | 本 Skill 不自动嵌图 | 写文字定位「见图 N（未嵌入）」；**不放假图/假曲线** |
| 无 office-renderer 且无本地渲染器 | 环境缺渲染器 | `renderer_available=false`；不声称已渲染；`limits` 说明 |

## Hard constraints

- **不编造数字/图表/图注**：数字、图号、表号、引用编号必须来自材料并带 source；缺失写「材料未提供」，不补造。
- **不整段粘贴**：论文段落必须改写为要点与讲稿；单页不堆摘要。
- **每页一个角色**：标题前缀 `问题｜/方法｜/结果｜/限制｜/结论｜`；结果页与限制页不得省略。
- **备注与正文分离**：notes 只放 `notes` 字段，不混入 bullets；备注不进入 `slides_text.txt`。
- **result.json 不手填**：一律由 `assemble_result.py` 从真实产物汇总；`status` 由校验决定。
- **版本可回退**：编辑 = 改 spec 后确定性重跑；保留历史 spec，不手工改 pptx 而不回写。
- **不修改 `scripts/`**：10 个 `.py` 与 `Shared_Skills/` 逐字节一致（`tests/run_tests.py` 的 `package_audit` 会校验）。
- **正式产物不进 `skill/`**：`skill/` 只放 SKILL.md、脚本、工具与参考文档；示例必须标注「示例（synthetic）」。
- **不声称未发生的渲染**：没有真实 PDF/PNG 时，`renderer_available=false`，交付说明写「未渲染验证」。

## Budget

官方单次执行预算（题面）：**64 model requests / 900 秒 / 单响应 16384 token**。

| 项 | 建议/实测 |
|---|---|
| 读材料 + 写 `source_material.txt` | ≤ 6,000 token（只读摘要/结果/限制段，不读全文） |
| 页序 + slidespec（8 页） | ≤ 4,000 token |
| 四步脚本（每轮） | 4 次工具调用；stdout ≤ 800 token（只读退出码与摘要字段） |
| 单案例四步耗时（实测 8 页 deck） | 3.9–5.8 s（verify 0.18–0.24 / build 1.8–2.7 / validate 1.7–2.7 / assemble 0.2） |
| 渲染（office-renderer / 本地） | 1 次调用；实测 8 页 deck 约 8.0–8.3 s（PowerPoint COM） |
| 修复迭代 | 最多 3 轮（source → 数字 → 结构） |
| 单 deck 总计 | ≤ 15,000 token；脚本 + 渲染约 12–14 s |

## 最小调用示例（示例（synthetic））

> **示例（synthetic）**：以下材料、spec 与输出均为**合成示意**，只用于说明接口与调用顺序，
> **不是任何正式案例结果**，也不得当作预制答案提交。

`demo_material.txt`（合成，2 条事实 + 2 个定位）：

```text
# 源材料提取稿（合成示例）
## Abstract
示例方法在 3 个数据集上将误差从 10.0% 降到 7.5%。

## SOURCE INDEX
demo paper, Abstract
demo paper, §2 Method

## KEY NUMBERS
3 10.0 7.5
```

`demo_spec.json`（合成，封面 + 2 内容页）：

```json
{
  "case_id": "demo_synthetic",
  "title": "示例（synthetic）：两页最小 deck",
  "n_slides": 3,
  "slides": [
    {"role": "问题", "title": "问题｜误差还能再降吗？",
     "bullets": ["示例任务在 3 个数据集上评估", "基线误差 10.0%"],
     "notes": "合成示例：只说明接口，不代表真实研究结论。",
     "source": "demo paper, Abstract"},
    {"role": "结果", "title": "结果｜误差降到 7.5%",
     "bullets": ["示例方法在 3 个数据集上均低于基线", "误差由 10.0% 降至 7.5%"],
     "notes": "合成示例：数字仅用于演示回查，不可引用。",
     "source": "demo paper, §2 Method"}
  ]
}
```

调用（示例（synthetic））：

```powershell
python skill/scripts/verify_sources.py  demo_spec.json demo_material.txt out_demo\
python skill/scripts/build_pptx.py       demo_spec.json out_demo\
python skill/scripts/validate_outputs.py demo_spec.json out_demo\ --kind pptx --preflight out_demo\preflight.json
python skill/scripts/assemble_result.py  demo_spec.json out_demo\
# 本机可选（脚本在仓库 local_tools/，沙箱内跳过）：
# powershell.exe -NoProfile -ExecutionPolicy Bypass -File local_tools\render_preview.ps1 -Pptx out_demo\presentation.pptx -OutDir out_demo
```

示意输出（示例（synthetic），实际运行后应得到）：

```text
out_demo\source_check.json   all_anchored=true, n_problems=0, n_checked=2
out_demo\presentation.pptx   3 页（1 封面 + 2 内容），原生文本框 + 备注
out_demo\evidence.json       n_slides=3, 每页 source 非空
out_demo\slides_text.txt     仅页面正文（不含 notes）
out_demo\preflight.json      all_pass=true（6/6）
out_demo\result.json         status=complete
out_demo\presentation.pdf    3 页（渲染成功时）；render_check.json.renderer_available=true
```

## 官方工具适配（摘要）

| 工具 | 平台运行时 | 本机实测（2026-12-09） | 本 Skill 处置 |
|---|---|---|---|
| `office-renderer` | 用它导出真实 PDF/PNG | 命令不存在；PowerPoint COM 16.0 可用 | 平台优先调用；本机用仓库 `local_tools/render_preview.ps1` 真实导出（不上传）；都没有 → `renderer_available=false`，不声称已渲染 |
| `font-discovery` | 列出可用字体 | 命令不存在；`Microsoft YaHei`/`SimHei`/`Noto Sans SC` 可用 | 不硬编码字体；渲染后记录实际字体名 |
| `pdf-render-tool` | PDF→图像复核 | 命令不存在；用 PyMuPDF/pypdf | 本地用 PyMuPDF 核对页数与字体 |

详见 `references/platform_tools.md`。**不伪造缺失软件的状态**：本机没有 `office-renderer` 就写没有，
但本机 PowerPoint COM 的真实导出会如实记录为 `Microsoft PowerPoint COM (16.0)`。

## 已知限制（如实披露）

1. **不自动嵌入论文图表**：共享构建器只渲染文本要点。需要图的页写文字定位；要放原图须在 PowerPoint 中手工插入，
   且必须保留图注编号与来源。**不会**生成占位图或假曲线。
2. **不自动套用组织方模板**：`build_pptx.py` 使用 python-pptx 默认母版的空白版式（13.333×7.5 in），
   `inspect_template.py` 只能诊断模板结构。若 `case.json` 要求特定母版/配色/页脚，需在构建后手工套版，
   或由调用方在 spec 外补充模板步骤——**当前版本不承诺模板一致性**。
3. **无自动逐页 diff**：版本对比靠「保留 v1 spec + 只改目标页 + 重跑断言」；
   原生 pptx 可用 PowerPoint 的「比较」功能人工复核，脚本不产出 diff 文件。
4. **数字门禁的位置**：`verify_sources.py` 只对 `panels[].points` 做数字锚定，PPTX 的数字回查由
   Workflow 第 2 步的命令与 `tests/run_tests.py` 承担；平台运行时若跳过该命令，数字只剩人工核对。
5. **页脚/页码不存在**：构建器不写页码与页脚；需要时在模板或后处理中添加。
6. **字体依赖渲染端**：pptx 不嵌入字体，PDF 预览的字体由渲染端决定；换机器可能替换。
7. **官方隐藏案例未公开**：3 个固定案例的 `case.json` 与 `output_contract` 字段名未知；
   本 Skill 只在自建夹具与 V2 回归夹具上实测，不代表官方得分。

## 目录结构

```text
SKILL.md                        本入口（用途/Workflow/Validation/Failure modes/Hard constraints/Budget/示例）
references/slide_grammar.md     页序、标题、要点、备注、来源、版本编辑规则
references/platform_tools.md    office-renderer / font-discovery / pdf-render-tool 的平台与本地实测
（本地渲染脚本不随包上传；见仓库 local_tools/render_preview.ps1）
scripts/                        10 个共享 .py（逐字节复制，不修改）
  verify_sources.py             页级来源锚定
  build_pptx.py                 原生 pptx + evidence.json + slides_text.txt
  validate_outputs.py           机械 preflight
  assemble_result.py            result.json 组装
  fig_common.py                 pptx 文本抽取等共享实现
  extract_pdf.py                PDF 页级文本（可选输入准备）
  inspect_template.py           模板结构诊断（可选）
  （render_abstract / render_chart / render_schematic 为同族工具，本题不调用）
```

正式案例产物在仓库 `works/`，测试夹具在 `tests/`，**都不进入上传的 skill 包**。

## 包体实测（官方限制：≤50 个 UTF-8 文本文件 / 单文件 ≤500KB / 合计 ≤2MB / 无 symlink）

实测（2026-12-09，`python tests/run_tests.py` 的 `package_audit` 块，14 个文本文件）：

| 指标 | 实测 | 限制 | 结论 |
|---|---|---|---|
| 文本文件数 | 14 | ≤ 50 | 通过（28%） |
| 合计 | 94,618 B（92.4 KB） | 2,097,152 B | 通过（4.5%） |
| 最大单文件 | 21,329 B（`SKILL.md`） | 512,000 B | 通过（4.2%） |
| symlink | 0 | 0 | 通过 |
| 非 UTF-8 | 0 | 0 | 通过 |
| 图形/Office 产物 | 0 | 0（正式产物不得入 skill/） | 通过 |
| `scripts/*.py` | 10 个，与 `Shared_Skills/` 逐字节一致 | 10 | 通过 |

（精确字节以 `tests/test_v3_output.txt` 的 `package_audit` 行为准；本表为同一命令的实测快照。）

## 版本与维护

- 版本：V4（2026-12-10）。相对 V2/V3 的改动见 `../changelog_v2_v3.md` 与 `../v4_report.md`。
- 旧回归 **13/13 案例块、233/233 断言通过**；V4 编辑测试 **6/6 通过**。真实 GW150914 8 页 deck 仅改第 6、7 页，其他 6 页 canonical XML/rels 不变，WPS 已导出 8 页 PDF/PNG。
- 包体现为 15 个脚本：旧 10 个 + V4 编辑 5 个；均与 `Shared_Skills/` 当前副本逐字节一致。上表是 2026-12-09 的 V3 快照，最新字节以 `tests/test_v3_output.txt` 为准。
- 升级共享脚本后必须重跑 `tests/run_tests.py` 与 `tests/build_works.py`，
  并确认 `scripts/` 与 `Shared_Skills/` 逐字节一致。
- 复跑入口：`python tests/run_tests.py`（自测）、`python tests/build_works.py`（重建 works）。
