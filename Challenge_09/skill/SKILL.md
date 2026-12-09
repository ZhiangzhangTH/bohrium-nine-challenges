---
name: academic-ppt-template-adapter
description: 学术 PPT 模板与格式适配（V3）。把论文内容写进**真实** PowerPoint 模板的母版/版式/占位符：apply_template.py 按版式名选择 layout，用 add_slide(layout) 克隆占位符，把标题/正文/页脚/页码写入 p:ph（TITLE idx0 / BODY idx1-2 / FOOTER idx11 / SLIDE_NUMBER idx12），保存后重新打开 .pptx 逐页断言 slide_layout.name、shape.is_placeholder、placeholder_format.idx、页脚来源与「无手写文本框」，并输出 template_inheritance.json。附 inspect_template 结构清单、verify_sources 来源锚定、validate_outputs 预检与 assemble_result 汇总。本地无 soffice 时如实标 renderer_available=false，不伪造渲染一致性。
---

# 学术 PPT 模板与格式适配（ppt-710fbc72，V3）

把一篇学术论文适配到**指定模板**，生成一册原生可编辑 `.pptx`，并让「母版 /
版式 / 占位符继承」成为**可回读验证的事实**，而不是版式名字符串。

## 这个 Skill 解决什么

- 输入：`/input/case.json`（含论文/材料路径与模板路径）、`task.md`、模板
  `template.pptx`（或 `.potx`）。
- 输出：`/app/output/presentation.pptx`、`template_inheritance.json`、
  `evidence.json`、`slides_text.txt`、`template_info.json`、
  `source_check.json`、`preflight.json`、`result.json`。
- 核心主张：**内容进入真实占位符**。每页 `slide.slide_layout.name` 等于目标
  版式；承载内容的每个 shape `is_placeholder == True` 且
  `placeholder_format.idx` 匹配；页面占位符 `spPr` 无 `<a:xfrm>`（位置/尺寸
  继承自版式）；页脚是 `type="ftr" idx=11` 的真实占位符；页码是 `slidenum`
  域；全册没有承载正文的手写文本框。

## 依赖与环境

| 项 | 说明 |
|---|---|
| Python | 3.9+（实测 3.11.9） |
| python-pptx | >= 0.6.21（实测 1.0.2） |
| 共享脚本 | `scripts/` 下 10 个共享脚本与平台 `Shared_Skills/` **逐字节一致**（assemble_result / build_pptx / extract_pdf / fig_common / inspect_template / render_abstract / render_chart / render_schematic / validate_outputs / verify_sources） |
| 本题新增 | `scripts/apply_template.py`（唯一新增脚本） |
| 渲染 | 官方平台 `office-renderer` 负责 pptx→PDF/PNG 预览；`font-discovery` 负责字体枚举与替换建议。本地若两者缺失，`renderer_available=false`，只做结构回读，**不声称渲染一致** |

字体策略：模板主题字体设为 `Arial`（拉丁）+ `Microsoft YaHei`（中文）。没有
`font-discovery` 时，请以「字体族名 + 字号 + 主题色引用」记录在
`template_inheritance.json` 的 `explicit_size_pt` 与 `slides_text.txt`，交付时
由平台渲染器复核；缺字体时**不要**改成随手可得的字体并假装版式未变。

## Workflow

> 平台路径：输入 `/input/case.json`、模板 `/input/template.pptx`；工作目录
> `/app/work`；产物 `/app/output`。本地仓库等价：`works/<case_id>/` 为输出，
> `works/_fixtures/template.pptx` 为示例模板（示例，synthetic）。

1. **读材料 + 模板路径**：读 `case.json` / `task.md`，确认论文（PDF 或文本）、
   模板路径、页数、受众与时长。每页要点先映射到论文图/表编号（Figure 1、
   Table 2…），保证「页内内容与源论文图表对得上」。
2. **解析模板结构（不猜版式名/idx）**：
   ```bash
   python scripts/inspect_template.py /input/template.pptx /app/work
   # -> /app/work/template_info.json（masters → layouts → placeholders 的 idx/type/name）
   ```
   同时用 python-pptx 读一次版式几何（left/top/width/height），确认目标版式
   确实有 TITLE/BODY/FOOTER/SLIDE_NUMBER；缺哪个就在第 3 步换版式或换模板。
3. **选版式**：从 `template_info.json` 选定 `master`、`cover_layout`、
   `content_layout`、`section_layout`、`two_column_layout`，以及
   `placeholder_targets`（title idx0 / subtitle idx1 / body idx1 /
   body_right idx2 / footer idx11 / slide_number idx12）。版式名必须与
   `template_info.json` 完全一致，否则 `apply_template.py` 直接报错并列出可用
   版式（exit 2），不会静默退回空白版式。
4. **写 `slidespec.json` + `source_material.txt`**：
   - `slides[]` 只放**内容页**（封面由 `title`/`subtitle` 自动生成），每页含
     `kind`（content / section / two_column）、`layout`（可省略，省略时按
     `kind` 回落到 `content_layout`）、`bullets` 或 `columns.left/right`、
     `notes`、`footer`、`source`。
   - `source_material.txt` 放逐条 `source` 能锚定的原文片段；文件末尾加
     `# SOURCE INDEX`，逐行抄写每个 `source` 字符串（`verify_sources.py`
     要求 source 能在材料中逐字找到）。
5. **来源锚定**：
   ```bash
   python scripts/verify_sources.py /app/work/slidespec.json /app/work/source_material.txt /app/work
   # -> source_check.json；UNSPECIFIED / 找不到原文 -> exit 1
   ```
6. **真实占位符套用（主路径）**：
   ```bash
   python scripts/apply_template.py /app/work/slidespec.json /app/output \
       --template /input/template.pptx
   # -> presentation.pptx, template_inheritance.json, evidence.json, slides_text.txt
   ```
   `apply_template.py` 做的事（全部基于真实模板）：
   - `prs.slides.add_slide(layout)` 克隆版式占位符（不是新建文本框）；
   - 标题/正文写入克隆出的 `p:ph`，段落只设字号/加粗，项目符号由版式
     `lstStyle` 的 `buChar` 继承；
   - 页脚/页码是 PowerPoint 的 latent placeholder（python-pptx 默认不克隆），
     脚本从版式复制 `p:ph type="ftr" idx=11` / `type="sldNum" idx=12`，**清空
     `spPr` 的 xfrm** 后插入页面；页码写成 `<a:fld type="slidenum">` 域；
   - 保存后**重新打开** .pptx 回读断言（见下），把逐页映射写入
     `template_inheritance.json`；任何断言失败 -> exit 1，`all_pass=false`。
7. **结构预检**：
   ```bash
   python scripts/validate_outputs.py /app/work/slidespec.json /app/output \
       --kind pptx --preflight /app/output/preflight.json
   ```
   ⚠️ `--preflight` 必须给绝对路径（脚本默认写到当前工作目录）。
8. **汇总**：
   ```bash
   python scripts/assemble_result.py /app/work/slidespec.json /app/output
   python scripts/apply_template.py --finalize /app/output   # 把继承摘要并入 result.json
   ```
   `--finalize` 只做两件事：登记 `template_inheritance.json`；当继承断言失败时
   把 `complete` 降级为 `partial`。它不会把 `partial` 升回 `complete`。
9. **渲染（平台侧）**：用 `office-renderer` 导出 PDF/PNG 做逐页目视复核；用
   `font-discovery` 检查字体替换。本地无渲染器时，`evidence.json` 与
   `template_inheritance.json` 均记 `renderer_available=false`，并把
   「渲染一致性未验证」写进 `result.json` 的 `limits`。

### 最小调用示例（示例（synthetic），非正式案例结果）

`examples/synthetic_slidespec.json` 是一份 2 页的最小 spec（封面 + 1 内容页）。
在仓库根目录执行：

```bash
# 1) 生成示例模板（仅本地自测用；平台用 /input/template.pptx）
python tests/fixtures/make_template.py /tmp/template.pptx

# 2) 套用（把 spec 里的 template.file 指向 /tmp/template.pptx，或直接传 --template）
python skill/scripts/apply_template.py \
    skill/examples/synthetic_slidespec.json /tmp/out --template /tmp/template.pptx

# 3) 期望输出（节选，完整见 examples/synthetic_expected.txt）
#    exit 0
#    {"n_slides": 2, "layouts_used": ["封面版式", "内容版式"], "all_pass": true}
```

`examples/synthetic_expected.txt` 里的 `template_inheritance.json` 片段是
**示例（synthetic）**，不是任何正式案例的结果。

## Validation

`apply_template.py` 保存后重新打开 `.pptx`，逐页执行下列断言，结果写入
`template_inheritance.json`（`assertions` + 每页 `checks`）：

| 断言 | 判定方式（回读真实文件） |
|---|---|
| 版式名匹配 | `slide.slide_layout.name == slidespec 目标版式名` |
| 母版匹配 | `slide.slide_layout.slide_master.name == 目标母版名` |
| 占位符身份 | 每个内容 shape `is_placeholder is True` 且 `placeholder_format.idx` 等于目标 idx |
| 文本一致 | 占位符段落文本（含换行）与 slidespec 规范化后相等 |
| 位置继承 | 页面占位符 `p:spPr` 内**没有** `<a:xfrm>`，且 `left/top/width/height` 等于版式占位符 |
| 页脚来源 | 页面存在 `type="ftr" idx=11` 占位符，文本等于 `footer_text`/页脚覆盖值，且版式同样声明 idx11 FOOTER |
| 页码 | 页面存在 `type="sldNum" idx=12` 占位符，段落内含 `<a:fld type="slidenum">` 且只有一个 |
| 无手写文本框 | 全册「非占位符且含文本」的 shape 数 == 0 |
| 项目符号 | 页面正文段落无 `buChar`；版式正文占位符 `lstStyle` 含 `buChar` |
| 母版装饰 | 母版层装饰形状存在于母版，但**没有**被复制到页面 |
| 页数 | `len(prs.slides) == len(slides) + 1`（封面 + 内容页） |

辅助校验：`validate_outputs.py --kind pptx` 检查文件存在、pptx 可打开、有文本、
`evidence.n_slides` 与 spec 一致、无 UNSPECIFIED 来源。它**不**替代上面的继承
断言，也不认证科学正确性。

`tests/run_tests.py` 另有 14 个用例、162 条断言（含独立回读，不复用
`apply_template` 的判定代码），覆盖 V2 回归、模板解析、继承、错误格式、空
slides、模板缺失、损坏产物、缺 BODY、多任务连续、超长标题与来源缺失负例。

## Failure modes

| 情况 | 行为 |
|---|---|
| 模板文件不存在 | `apply_template.py` exit 2，stderr `template file not found: <绝对路径>`（同时列出尝试过的路径） |
| 模板不是可读 pptx/potx | exit 2，`template is not a readable .pptx/.potx: <path> (...)` |
| slidespec 不是合法 JSON | exit 2，`invalid JSON in slidespec: <path> (...)`，无 traceback |
| `slides` 为空 | exit 2，`spec.slides is empty; nothing to build` |
| 版式名不存在 | exit 2，`layout not found in template: '<name>'; available layouts: [...]` |
| 版式存在但缺 BODY/标题占位符 | exit 1，`layout '<name>' has no body placeholder (idx=1)...`，**拒绝退回手写文本框**，不产出 pptx |
| 页脚/页码占位符在版式中缺失 | exit 1，`layout '<name>' has no placeholder idx=11 (Footer)`；换版式或修模板，不要用文本框伪装页脚 |
| 继承断言失败（文本/位置/多出文本框） | 文件已写出，但 exit 1、`template_inheritance.all_pass=false`；`--finalize` 会把 `result.status` 降为 `partial` |
| 文本框溢出 | `fit` 块给出 `estimated_lines / capacity_lines / actions / needs_split`；在声明的字号阶梯内下探，最低 14pt（正文）/24pt（标题），仍超限则如实标 `needs_split=true`，**不把字号压到不可读** |
| 来源无法锚定 | `verify_sources.py` exit 1、`all_anchored=false`；`validate_outputs` 的「no UNSPECIFIED slide source」同时失败 |
| 字体缺失 | 记录字体族/字号；平台用 `font-discovery` 复核替换。本地不内嵌字体，也不声称字体一致 |
| 无渲染器 | `renderer_available=false`；`result.limits` 明确写「pptx→PDF/PNG 渲染一致性未验证」 |
| 产物被截断/损坏 | `validate_outputs.py --kind pptx` exit 1、`all_pass=false`（`pptx opens and contains slide text` 失败） |

## Hard constraints

1. **不得用版式名字符串冒充继承**：验收以 `is_placeholder=True` +
   `placeholder_format.idx` + 页面 `spPr` 无 `xfrm` 三项同时成立为准。
2. **正文不得写进手写文本框**：`apply_template.py` 不会在缺占位符时退回
   `add_textbox`；缺占位符就失败并说清楚缺哪个 idx。
3. **页脚必须来自占位符**：`type="ftr" idx=11`；页码必须是 `slidenum` 域。
   用普通文本框写页脚视为未完成。
4. **不压字号硬塞**：字号只能沿 `type_scale` 阶梯下探到下限；仍溢出要标
   `needs_split`，由作者拆页/精简。
5. **不整段粘贴论文**：每页要点是提炼后的短句，逐条标注来源（图/表/章节）。
6. **状态由校验决定**：`result.status` 来自 `preflight.all_pass` 与
   `source_check.all_anchored`，再由继承断言单向降级；不允许手改成 complete。
7. **不改共享脚本**：`scripts/` 下 10 个共享脚本必须与 `Shared_Skills/` 逐字节
   一致；本题只新增 `apply_template.py`。
8. **不伪造渲染/评分**：没有 `office-renderer` 就写 `renderer_available=false`；
   不编造 PDF/PNG 预览，不编造平台分数或隐藏案例结果。
9. **模板来源可追溯**：`template_inheritance.json` 记录 `template_sha256` 与
   `pptx_sha256`，他人可据此复跑比对。

## Budget

| 阶段 | 占比 | 实测（本地，无渲染） |
|---|---|---|
| 读材料 + 模板结构解析（inspect_template） | ~20% | < 1 s |
| 选版式 + 写 slidespec/source_material | ~20% | 人工/模型时间为主 |
| verify_sources | ~5% | < 1 s |
| apply_template（构建 + 回读断言） | ~30% | 7 页 deck 约 1.5–2 s |
| validate_outputs + assemble_result + finalize | ~10% | < 2 s |
| 证据/日志/报告 | ~15% | — |

单 deck（4–7 页）端到端：`works/build_works.py` 4 个案例 < 20 s；
`tests/run_tests.py` 14 用例 < 60 s。平台单次执行预算 64 model requests /
900 s，本流程无长耗时步骤，渲染由平台 `office-renderer` 承担。

## 模板准备规范（给需要自建模板的团队）

- 至少 3 个内容版式，每个都要有 `TITLE(idx0)`、`BODY(idx1)`（双栏再加
  `idx2`）、`FOOTER(idx11)`、`SLIDE_NUMBER(idx12)`；封面用
  `CENTER_TITLE(idx0)+SUBTITLE(idx1)`。
- 版式里的占位符必须设置**版式级几何**（left/top/width/height）；页面不要写
  `xfrm`，否则位置继承断掉。
- 页脚/页码在版式中保留 `p:ph type="ftr"/"sldNum"`；页面端由
  `apply_template.py` materialise。
- 主题字体请同时给 `a:latin` 与 `a:ea`（中英分设）；主题色用 accent1/2。
- 可用 `tests/fixtures/make_template.py` 作为参考实现（`--variant full`
  生成 4 个已命名内容版式；`minimal`/`no_body` 用于负例）。

## 已知限制（V3，如实标注）

1. **无本地渲染器**：本机没有 soffice/LibreOffice，也没有平台
   `office-renderer`，因此 `pptx → PDF/PNG` 的渲染一致性**未验证**；
   `renderer_available=false`。结构继承已通过回读验证，但「肉眼看到的效果」
   需要平台渲染复核。
2. **模板为示例（synthetic）**：`tests/fixtures/make_template.py` 生成，非组织方
   下发的 `.potx`；真实模板请按其母版/版式名替换 `slidespec.template`。
3. **只有 1 个母版**：示例模板用「1 母版 + 4 个已命名版式」满足「≥3 个内容
   版式」；多母版继承未在示例中覆盖（脚本按名称选择母版，逻辑上支持）。
4. **溢出为估算**：`fit` 块是按字号与版心宽度做的确定性估算，不是渲染测量；
   真实换行/字体度量以平台渲染为准。
