---
name: academic-report-organization
description: 学术汇报内容组织（V3）——把已有论文/研究材料组织成可讲、可答、可追溯、可编辑的汇报 deck。先读材料并锁定汇报目标/听众/时长/页数，再按听众选择叙事顺序；每页写唯一可检验主张、证据强度与问答口径到 speaker notes，产出 slidespec.json + source_material.txt，经 verify_sources → build_pptx → validate_outputs → assemble_result 生成 PPTX、逐页证据映射与 result.json；运行期用 office-renderer 出 PDF/PNG 预览，缺失时如实标注未渲染。
---

# 学术汇报内容组织（Academic Report Organization）— V4

V4 把原先主要靠提示词约束的页数、证据强度和问答准备变成脚本硬闸门：

```bash
python /skills/weekly-skill/scripts/run_deck_v4.py /app/work/slidespec.json \
    /app/work/source_material.txt /app/output --contract /input/case.json \
    --profile report --strict-numbers
```

`brief` 必须含 `goal/audience/duration_minutes/pages`，并满足 `pages == len(slides)` 与 `2 ≤ pages ≤ ceil(duration_minutes/3)`；每页必须有 `evidence_strength` 和含“问答”的备注。`visual` 可嵌入真实图，保存后校验 blob SHA-256、区域和纵横比。额外生成 `page_map.json`、`speaker_notes.md`、`render.json`、`manifest.json`；未调用渲染器时 `renderer_available=false`。旧四步入口仅用于兼容回归。

赛题：`challenge-20870c35`（CH08，学术汇报：组织页面，也保留证据映射）。

一句话：**先决定“对谁、用多久、讲哪几句”，再生成页面；页面上的每个论断都要能回到源材料的逐字位置，每页备注都要能应对追问。**

V3 的边界（如实声明）：

- 本 Skill 负责「从已有内容材料到可讲页面」的组织、取舍、证据映射与交付检查；**不负责**论文精读、学术写作成稿、科研绘图素材生产（由相邻课题承担）。
- 叙事顺序、听众定位、每页主张与问答口径由 **SKILL.md 规则 + 模型**完成；脚本只做结构化生成、来源锚定、机械预检与结果装配，**不理解语义**。
- `build_pptx.py` 使用 python-pptx 空白版式生成原生可编辑 PPTX；若官方 case 指定母版/模板，当前脚本**不会自动套用**，需二次套用或如实标为 `template_not_applied`（见 Failure modes）。
- 运行期仍必须在平台用 office-renderer 渲染后再判定字体/配色/母版合规。V4 本地案例可用 WPS 做独立视觉复核，但 WPS 不属于 Skill 运行依赖，未调用时仍写 `renderer_available=false`。

## 适用与不适用

| | 内容 |
|---|---|
| **适用** | 已有论文 PDF/正文、实验记录、图表清单或结题材料；需要在组会、答辩、评审、合作方简报等场景做 3–40 分钟的汇报；需要逐页证据映射、讲稿备注与问答准备；需要可编辑 PPTX 而非截图。 |
| **不适用** | 没有源材料、要求凭空生成研究结论；需要补做实验/统计/绘图；需要像素级复刻复杂母版（只能二次套用）；需要把论文改写成投稿稿件。 |
| **输入不足时** | 缺图/缺表：不伪造，页面用文字引用 `Fig. N` 并在 notes 标注“图未随材料提供”；缺关键数值：写“未报告”，标证据强度为弱；`/input/case.json` 字段未知：先读实际文件，不按标签猜内容。 |

## 输入 / 输出

**输入**（运行期）：

- `/input/case.json` + `task.md`：案例说明、材料路径、约束；可能含 `output_contract`（必须原样透传）。
- 材料：PDF（用 `pdf-text-tool` / `extract_pdf.py` 读取）、纯文本、实验记录、图表清单。**以实际文件为事实依据，不按领域标签补造数据。**
- 汇报参数：`goal`（这次汇报要达成什么）、`audience`、`duration_minutes`、`pages`（若未给，按页预算规则推导）、`template`（可选）。

**输出**（`/app/output`）：

| 文件 | 内容 | 生成方式 |
|---|---|---|
| `presentation.pptx` | 标题页 + N 个内容页；每页 title/bullets/speaker notes | `build_pptx.py` |
| `evidence.json` | 逐页 `slide_index/title/source/n_bullets/has_notes` + `renderer_available` | `build_pptx.py` |
| `slides_text.txt` | 幻灯片正文文本快照（**不含 notes**） | `build_pptx.py` |
| `source_check.json` | 逐页来源锚定结果（`all_anchored` / `problems`） | `verify_sources.py` |
| `preflight.json` | 机械预检（文件存在、pptx 可打开、页数、无 UNSPECIFIED） | `validate_outputs.py` |
| `result.json` | `case_id/status/files/counts/verification/source_anchoring/output_contract` | `assemble_result.py`（**禁止手写**） |
| `speaker_notes.md` | 逐页完整备注（notes 不在 slides_text.txt 中，单独落盘便于复核） | 工作流第 9 步 |
| `page_map.json` | 页级证据映射：`claim/evidence_strength/source/qa_count/notes_markers` | 工作流第 9 步 |
| `render.json` | 渲染器探测记录：`renderer_available`、`pdf/png`、字体探测；未渲染时必须为 `false/null` | 工作流第 9 步 |
| `manifest.json` | 版本记录：每页证据强度、source、全部产物字节数与 sha256 | 工作流第 9 步 |

中间产物：`/app/work/source_material.txt`（逐字摘录的事实底座）、`/app/work/slidespec.json`。

## Workflow

安装位置约定：Skill 根目录记为 `$SKILL_DIR`（官方安装后为 `/skills/weekly-skill`，提交入口为 `/app/submission/SKILL.md`）；脚本在 `$SKILL_DIR/scripts/`。若 shell 未定义该变量，直接用 `SKILL.md` 所在目录的绝对路径替换。运行期工作目录 `/app/work`，产物写 `/app/output`（平台已创建；本地运行需先 `mkdir`）。

严格按以下 9 步执行，**任一步失败先修复再继续**；不要为了“跑通”改验证结果。

### 1. 读材料 + 锁定汇报目标 / 听众 / 时长 / 页数

1. 读 `/input/case.json`、`task.md` 与全部材料；把材料原文**逐字**落成 `/app/work/source_material.txt`（可加节标题与 `[S##]` 定位号，但不改写原句）。
2. 写清四件事，写入 slidespec 的 `brief`：
   - `goal`：这次汇报要对方**做什么判断/决定**（不是“介绍论文”）。
   - `audience`：先验知识、关注点、最可能的质疑（决定背景比例、术语解释、证据深度）。
   - `duration_minutes`：净讲述时间（不含问答）。
   - `pages`：内容页数（标题页不计）。
3. **页数服从时长**（硬规则）：`2 ≤ pages ≤ ceil(duration_minutes / 3)`，且 `pages == len(slides)`。
   - 15 min → 最多 5 页；20 min → 最多 6 页；30 min → 最多 10 页；10 min → 最多 4 页。
   - 超预算时合并页面或删减次要结果，**不要**靠加快语速硬塞。
4. 听众画像（用于第 2、3 步取舍）：

   | 听众 | 先验 | 关注 | 背景比例 | 术语 | 证据深度 | 常见追问 |
   |---|---|---|---|---|---|---|
   | 课题组组会 | 高（同领域） | 方法细节、进度、可复现性 | 低（1 页内） | 可用行话 | 方法/失败案例 | 算力、复现、消融 |
   | 答辩/评审 | 中（跨方向） | 创新点、边界、证据强度 | 中 | 解释关键术语 | 结论 + 证据分层 | 新颖性、外推、对照 |
   | 基金/管理 | 低（非专业） | 价值、风险、时间表 | 高 | 少用行话 | 结论 + 风险 | 能不能落地、还要多少钱 |
   | 实验/产业合作方 | 中（懂领域不懂计算） | 能用什么、还缺什么 | 中 | 解释计算口径 | 验证覆盖、失败模式 | 合成性、验证到哪步 |

### 2. 确定叙事顺序（不是按论文目录搬运）

在「问题 → 方法 → 结果 → 结论」骨架上按听众重排，形成起承转合：

| 场景 | 推荐顺序 | 取舍原则 |
|---|---|---|
| 组会（方法/进度） | 问题 → 方法/飞轮 → 规模结果 → 验证 → 外溢能力 → 结论 | 方法与失败点占一半；结果服务于“为什么可信” |
| 答辩/评审 | 问题与边界 → 创新点 → 证据强度分层 → 结论与投入建议 | 先定边界，再讲创新；证据按层给，不整体外推 |
| 合作方/实验 | 交付物是什么 → 验证到哪一步 → 可用清单 → 风险 → 合作建议 | 把“计算稳定”与“可合成”分开讲 |
| 短汇报（≤10 min） | 问题 → 关键结果 → 结论/下一步 | 只保留一条主线，方法压到 1 页或并入问题页 |

规则：每页只承担**一个**主张；同一材料换听众时，**重写**页面取舍、标题与 notes，而不是只换称呼。

### 3. 每页写「唯一主张 + 证据强度 + 问答口径」到 notes

对每一页：

- `title`：一句**可检验的主张**（不是“背景/方法/结果/结论”这类栏目名），尽量含关键数字或方向。
- `bullets`：3–5 条可定位支撑点；每条都能在源材料找到出处；不整段照抄摘要。
- `evidence_strength`：`强 | 中 | 弱 | 不适用`。
  - 强：原文明确报告、有对照/复核；
  - 中：计算/回溯验证、单一数据集、或需外推；
  - 弱：建议、假设、外推、材料未报告；
  - 不适用：纯背景/方法页；**结论页必须是 强/中/弱**。
- `notes`：必须同时包含三块（缺一不可，测试会检查）：
  ```text
  【讲解要点】
  1. 这页对当前听众只讲什么（一句话）。
  2. 关键数字/图的口径与限定词。
  3. 与上一页/下一页的衔接。
  【证据强度】强/中/弱：为什么，以及适用边界。
  【问答口径】
  Q1: “最可能的质疑？” → A: 用哪页/哪个来源回答，口径是什么。
  Q2: “第二个质疑？” → A: ……
  ```
- notes 是**讲稿 + 答问**，不是页面文字的复读：页面写结论，notes 写“怎么讲、被问到怎么答”。
- 建议/事实分开：`建议` 页证据强度只能取 `弱`，并在 notes 写明“本页为建议，不是论文结论”。

### 4. 写 slidespec.json + source_material.txt

`slidespec.json` schema：

```json
{
  "case_id": "从 /input/case.json 复制",
  "title": "deck 标题",
  "n_slides": 7,
  "brief": {"goal": "…", "audience": "…", "duration_minutes": 20,
            "pages": 6, "narrative": "问题→方法→结果→验证→结论"},
  "output_contract": {"…": "从 case.json 原样透传；缺失字段写 null，不编造"},
  "slides": [
    {"title": "可检验主张（一句话）",
     "bullets": ["支撑点 1", "支撑点 2", "支撑点 3"],
     "notes": "【讲解要点】…\n【证据强度】中：…\n【问答口径】\nQ1: … → A: …\nQ2: … → A: …",
     "source": "源材料中逐字出现的句子（不是节标题，不是‘文献推测’）",
     "evidence_strength": "强"}
  ]
}
```

- `n_slides` = 内容页数 + 1（含标题页），必须与 `len(slides)+1` 一致。
- `source` 选**逐字原句**；一页涉及多节时，`source` 放主来源，其余在 notes 注明（如“另见 [S24]”）。
- 数字纪律：页面（标题 + bullets + notes）出现的每个数字都必须能在 `source_material.txt` 中逐字找到；派生数字（如百分比差值）要么不用，要么在 notes 标明“由 X 与 Y 计算”。
- **已知盲区（必须人工补位）**：共享脚本 `verify_sources.py` 的数字锚定只遍历 `panels`（图形摘要），**不检查 slides 的 bullets/notes**。因此本 Skill 把“页内数字回查”列为第 4 步的强制人工检查，并在 `tests/run_tests.py` 里对全部演示案例做机械复核。

### 5. `verify_sources` — 来源锚定

```bash
python "$SKILL_DIR/scripts/verify_sources.py" /app/work/slidespec.json \
    /app/work/source_material.txt /app/output
```

- 产出 `source_check.json`：逐页 `group/id/problem`；`all_anchored=false` 时 rc=1。
- rc=1 → 回到第 4 步修 `source` 或补材料；**不得**改 `source_check.json` 掩盖。
- 说明：`--strict-numbers` 只对 `panels` 生效，对 pptx 的 `slides` 无效；不要误以为加了参数就检查了页内数字。

### 6. `build_pptx` — 生成可编辑 PPTX

```bash
python "$SKILL_DIR/scripts/build_pptx.py" /app/work/slidespec.json /app/output
```

产出 `presentation.pptx`（标题页 + N 内容页、原生可编辑文本、speaker notes）、`evidence.json`、`slides_text.txt`。
`slides=[]` → rc=2；非法 JSON/文件不存在 → rc=2（stderr 一行，无 traceback）。

### 7. `validate_outputs` — 读真实文件的机械预检

```bash
python "$SKILL_DIR/scripts/validate_outputs.py" /app/work/slidespec.json \
    /app/output --kind pptx --preflight /app/output/preflight.json
```

当前 `--kind pptx` 检查 5 项：`presentation.pptx` 存在、`evidence.json` 存在、pptx 可被 python-pptx 打开且有文本、evidence 页数 == `len(slides)+1`、无 UNSPECIFIED source。rc=0 才 `all_pass=true`。
它**不检查**字体、配色、母版、溢出、页数是否服从时长——这些由第 9 步渲染检查与工作流规则负责。

### 8. `assemble_result` — 机械装配 result.json

```bash
python "$SKILL_DIR/scripts/assemble_result.py" /app/work/slidespec.json \
    /app/output --contract /input/case.json
```

`status` 由 `preflight.all_pass` **且** `source_check.all_anchored` 决定（`complete` / `partial`）；`output_contract` 从 `--contract` 透传；`limits` 在 partial 时写明原因。
**不要手写 result.json。** 注意：共享装配器只枚举固定文件名，`slides_text.txt` / `speaker_notes.md` / `render.json` 不进入 `result.files`；用第 9 步的 `manifest.json` 作为完整文件台账。

### 9. 渲染预览 + 版本记录 + 交付核验

```bash
# 平台运行期（有 office-renderer 时）
#   调用 office-renderer 把 /app/output/presentation.pptx 渲染为 PDF，再转 PNG 逐页预览
# 本地/无渲染器时：
python - <<'PY'
# 只做结构探测：pptx 能否打开、页数、notes 数、字体探测；不写 pdf/png
PY
```

应产出（可复核性记录；若运行时未生成，不影响 `result.json` 的机械有效性，但需在交付说明中标注缺失）：

- `render.json`：`renderer_available`（true/false）、`pdf`/`png`（路径或 null）、`structural_check`、`font_probe`。
  **没有真正渲染时写 `renderer_available=false`、`pdf=null`、`png=null`，不得声称已渲染。**
- `manifest.json`：每页 `evidence_strength`、`source`、全部产物字节数与 sha256、`pipeline_rc`。
- `page_map.json`：页级证据映射，结构为
  `{case_id, audience, duration_minutes, pages, page_map:[{slide_index, claim, evidence_strength, source, n_bullets, qa_count, notes_markers}]}`。
- 若平台渲染发现溢出/缺字/配色/母版问题：回到第 3 步改 spec，再重跑 5–8 步；**改完必须重新装配 result.json**。
- 若 case 提供 `.pptx/.potx` 模板：先 `inspect_template.py` 记录母版/版式/占位符，再决定二次套用；未套用时 `render.json.template_applied=false`，并在交付说明中标注。

## 平台工具适配（官方 resources）

官方 `challenge.json` 列出的资源：`scientific-python`、`official-deepseek-harness`、`pdf-text-tool`、`pdf-render-tool`、`ocr-tool`、`latex-compiler`、`office-renderer`、`font-discovery`、`browser-automation`。本 Skill 的实际用法与本地状态：

| 官方资源 | 本 Skill 的用途 | 运行期约定 | 本地实测（2026-12-09） |
|---|---|---|---|
| `office-renderer` | **运行期唯一认可的 PPTX→PDF/PNG 渲染路径**；用于检查字体、配色、母版、溢出 | 第 9 步调用；成功则 `render.json.renderer_available=true` 并记录 pdf/png 路径；失败则保留 pptx、记录错误、不得声称已渲染 | ❌ 本地无 `soffice`/`libreoffice`/office-renderer；`renderer_available=false`，未生成 PDF/PNG |
| `font-discovery` | 渲染前确认 CJK 字体可用，避免缺字方框 | 渲染前探测；把可用字体写入 `render.json.font_probe` | ❌ 无该服务；用 `matplotlib.font_manager` 代探，实测有 Microsoft YaHei / SimHei / Noto Sans SC |
| `pdf-render-tool` | 把 PDF 材料/导出件转图预览 | 材料为 PDF 时用于抽页预览；pptx 预览仍走 office-renderer | ⚠️ 本地未提供；未用于本地产物 |
| `pdf-text-tool` | 读取 PDF 材料正文，供逐字摘录 | 第 1 步抽取原文 → `source_material.txt` | ⚠️ 本地未提供；`extract_pdf.py` 可作后备（pypdf） |
| `scientific-python` | python-pptx / matplotlib 运行环境 | 依赖 python-pptx ≥ 0.6.21（本机 1.0.2） | ✅ Python 3.11.9 |
| `official-deepseek-harness` | 官方评测执行（3 案例 × 3 次） | 按 `/input/case.json` + `/app/output/result.json` 契约运行 | ⚠️ 本地无隐藏案例，未运行 |

> `official_tasks/CH08_.../` 本地只有 `task.md`、`challenge.json`、`config.json`，**未提供 `environment/resources.yaml`**；上表以 `challenge.json` 的 resources 列表与平台规则为准，官方环境是否预装上述服务未实测。

## Validation

机械闸门（脚本，读真实文件）与语义闸门（规则 + 模型，测试中可执行化）：

| 闸门 | 实现 | 通过条件 | 失败表现 |
|---|---|---|---|
| 来源锚定 | `verify_sources.py` | 每页 `source` 非空、非 UNSPECIFIED，且逐字出现在 `source_material.txt` | rc=1，`source_check.json.problems` 列出页号/原因 |
| PPTX 可编辑 | `validate_outputs.py --kind pptx` | pptx 可被 python-pptx 打开、含文本块 | rc=1 |
| 页数一致 | 同上 | `evidence.n_slides == len(slides)+1` | rc=1 |
| 无空来源 | 同上 | evidence 中无 UNSPECIFIED | rc=1 |
| 结果装配 | `assemble_result.py` | `status=complete` 需 `all_pass && all_anchored` | `status=partial` + `limits` |
| **页数服从时长** | SKILL 规则 + `run_tests.py` 断言 | `2 ≤ pages ≤ ceil(duration/3)` 且 `pages == len(slides)` | 规则判违规（**共享脚本不拦**，已如实记录） |
| **页内数字锚定** | 人工检查 + `run_tests.py` 断言 | 标题/bullets 的每个数字都能在材料中逐字找到 | 测试侧拦截（**verify_sources 只查 panels**，见第 4 步盲区） |
| **每页唯一主张** | 规则 + 测试断言 | title 是可检验断言，不是栏目名；长度 ≥ 10 | 测试失败 |
| **备注三件套** | 规则 + 测试断言 | notes 含 `【讲解要点】【证据强度】【问答口径】`、≥2 组 `Q→A` | 测试失败 |
| **证据强度合法** | 规则 + 测试断言 | `强/中/弱/不适用`；结论页不得为 `不适用` | 测试失败 |
| **听众差异** | 规则 + 测试断言 | 同材料两版：术语密度、标题、notes 均不同 | 测试失败 |
| 渲染/模板 | `render.json` + `manifest.json` | 只有真实渲染才写 true/路径；否则 false/null | 记录为未验证 |

`source_check.json` 与 `preflight.json` 只做机械一致性检查，**不认证科学正确性**；科学判断仍需人工/评审。

## Failure modes

| 症状 | 原因 | 处置（不掩盖） |
|---|---|---|
| 页数与时长脱节（10 页塞 10 分钟） | 先写页再定时长 | 按 `pages ≤ ceil(duration/3)` 合并；宁可少讲一页 |
| 听众错配（对实验组堆 GNN 指标） | 未建听众画像 | 按第 1 步画像重写标题/术语/证据深度；notes 的 Q&A 换成本听众的质疑 |
| 来源漂移 | `source` 手写成节标题/记忆句 | verify rc=1 → 改成材料中的逐字原句；不得改 `source_check.json` |
| 页内数字被改写（如 736 写成 1,200） | verify_sources 不检查 slides 数字 | 第 4 步人工逐数回查；测试侧 `unanchored_numbers` 拦截；错误页改回或标“未报告” |
| 图表与结论不对应 | 结论强度超过图/数据支持 | 降 `evidence_strength`、在 notes 写适用边界；缺图时用 `Fig. N` 文字引用并标“图未随材料提供” |
| 图表分辨率不足/缺图 | 材料本身缺图或低清 | 不伪造图；页面改用文字结论 + 图号；必要时用 pdf-render-tool 重新取图，仍不行则标限制 |
| 公式/符号丢失 | PPTX 纯文本，上下标/特殊符号可能丢 | 用 Unicode 或文字写法（`meV/atom`）；notes 写口径；渲染后逐页检查，不声称公式已保真 |
| 模板/母版不合规 | `build_pptx` 只用空白版式 | 先 `inspect_template.py`；二次套用母版，或标 `template_applied=false` 并在 result/交付说明中标 partial 风险 |
| 字体缺失/缺字方框 | 渲染环境无 CJK 字体 | 用 font-discovery 探测；换字体或改渲染机；未渲染时不得判断字体合规 |
| 导出失败/超时 | office-renderer 不可用或 pptx 损坏 | 保留 pptx；`render.json` 记错误；重跑渲染；不要把“未渲染”写成“已通过” |
| 损坏产物 | pptx 被截断/传输损坏 | `validate_outputs.py` rc=1（pptx 打不开）→ 重新 build；不要手改二进制 |
| 空 slides / 非法 JSON | 输入错误 | build rc=2，stderr 一行；修 spec 后重跑 |
| 多任务连续串案 | 共用 outdir/全局状态 | 每案独立 `/app/output`；脚本无跨进程状态；测试含 3 连跑 |
| 官方 `case.json` 字段未知 | 按标签猜字段 | 先读实际文件；`output_contract` 原样透传；缺失写 `null`/`unknown`，不编造 |
| 页面文字溢出（build 阶段无法检测） | 文本框固定、无自动缩排 | 渲染后逐页看；压缩 bullet 到 ≤ 2 行；回到第 3 步改 spec |

## Hard constraints

- **不编造**：不编造数字、图表、来源、结论；材料没有的写“未报告/缺失”，并标证据强度。
- **不手写 result.json**：必须由 `assemble_result.py` 从真实文件装配；`status` 不由人填。
- **不改输入材料**：`source_material.txt` 只做逐字摘录；不写回原 PDF/数据。
- **页数服从时长**：先定时长再定页数；`pages ≤ ceil(duration/3)` 且 `≥2`。
- **每页一个主张**：title 不是栏目名；bullets 是压缩后的支撑点，不是摘要搬运。
- **备注必须可答问**：每页 notes 含讲解要点、证据强度、≥2 组 Q→A；结论页强度只能是 强/中/弱。
- **来源逐字锚定**：每页 `source` 必须是材料中逐字出现的句子；verify 失败先修 spec。
- **不伪造渲染/模板状态**：无 office-renderer 时 `renderer_available=false`、`pdf/png=null`；模板未套用就标未套用。
- **Skill 内不放正式产物**：`skill/` 只含 `SKILL.md` 与 `scripts/`；案例、测试、日志放 `works/`、`tests/`，不冒充官方答案。
- **不伪造 GITHUB_URL**：未取得公开仓库前不写 `GITHUB_URL.txt`。

## 最小调用示例（示例（synthetic），非正式案例结果）

以下 2 页示例**为说明接口而编造**（synthetic），数值为占位值，输出仅作接口示意，**不是**任何官方案例的答案。

```bash
mkdir -p /tmp/aro_demo && cd /tmp/aro_demo
cat > slidespec.json <<'JSON'
{
  "case_id": "demo_synthetic",
  "title": "示例：处理 A 提升指标（synthetic）",
  "n_slides": 3,
  "brief": {"goal": "demo", "audience": "demo audience", "duration_minutes": 10,
            "pages": 2, "narrative": "问题→结论"},
  "output_contract": {"case_id": "demo_synthetic", "duration_minutes": 10, "pages": 2},
  "slides": [
    {"title": "示例主张：处理 A 使指标从 10 提升到 18（synthetic）",
     "bullets": ["处理组指标 10 → 18", "对照组未处理"],
     "notes": "【讲解要点】\n1. 只讲这一条。\n【证据强度】中：合成示例，无外部验证。\n【问答口径】\nQ1: 对照是什么？ → A: 未处理组。\nQ2: 能外推吗？ → A: 不能，需外部验证。",
     "source": "处理 A 使指标从 10 提升到 18。",
     "evidence_strength": "中"},
    {"title": "示例结论：提升 8 个单位，但需外部验证（synthetic）",
     "bullets": ["提升 8 个单位", "下一步做外部验证"],
     "notes": "【讲解要点】\n1. 结论与边界一起讲。\n【证据强度】弱：单次合成示例。\n【问答口径】\nQ1: 为什么弱？ → A: 没有外部复现。\nQ2: 下一步？ → A: 外部验证。",
     "source": "提升 8 个单位，需外部验证。",
     "evidence_strength": "弱"}
  ]
}
JSON
cat > source_material.txt <<'TXT'
处理 A 使指标从 10 提升到 18。
提升 8 个单位，需外部验证。
TXT
python "$SKILL_DIR/scripts/verify_sources.py" slidespec.json source_material.txt out
python "$SKILL_DIR/scripts/build_pptx.py" slidespec.json out
python "$SKILL_DIR/scripts/validate_outputs.py" slidespec.json out --kind pptx --preflight out/preflight.json
python "$SKILL_DIR/scripts/assemble_result.py" slidespec.json out --contract slidespec.json
```

预期（本地实测）：四步 rc=0；`out/result.json.status=complete`；`out/preflight.json.all_pass=true`（5/5）；
`out/evidence.json.n_slides=3`；pptx 可被 python-pptx 打开、2 个内容页均有 notes；
无 office-renderer 时不得出现 PDF/PNG。正式案例请以 `/input/case.json` 的实际材料为准。

## Budget

- **官方执行预算**：64 次模型请求、900 秒、每次响应 16384 tokens（含推理）。本 Skill 单案例目标：1 次读材料 + 1 次写 spec + 4 次脚本调用，远低于预算。
- **内容规模**：3–7 个内容页；每页 3–5 条 bullet；notes 每页 150–320 字（讲解 + 2–3 组问答）。
- **本机实测**（2026-12-09，Python 3.11.9 / python-pptx 1.0.2）：单案例 verify+build+validate+assemble 约 **9–11 s**（3 次重复平均 10.7 s；4 个独立 Python 进程，主要开销是解释器与 matplotlib 导入）；4 个案例顺序执行约 **43 s**。仍在 900 s 执行预算内。
- **产物体积**：pptx 42–50 KB/案例；`evidence.json` 2–3 KB；`source_check.json` < 1 KB；`result.json` 2–3 KB。
- **Skill 包体**：11 个文件（`SKILL.md` + 10 个 `.py`），实测 **85,099 B（83.1 KB）**，最大文件 `SKILL.md` 26,301 B，脚本合计 58,798 B；远低于官方 50 文件 / 500 KB/文件 / 2 MB 总限额。
- **依赖**：Python ≥ 3.9、python-pptx ≥ 0.6.21（实测 1.0.2）；`fig_common` 需 matplotlib（实测 3.8.2）；无网络、无 GPU、无 LLM 生图调用。

## 文件与版本

- `scripts/`：16 个 `.py`（旧 10 个 + V4 新增 6 个）与共享模块 `Shared_Skills/` **逐字节一致**；V4 主用 `run_deck_v4.py`，旧四步入口保留回归。
- 版本：V4（2026-12-10）。旧回归 **108/108** 通过，V4 **7/7** 通过；GW150914 12 分钟 4 内容页案例含 1 个核验图像，WPS 导出 5 页 PDF/PNG。官方案例未公开，正式评分未验证；**未提交**，未生成 `GITHUB_URL.txt`。
- 与 V2 的差异：页预算/听众矩阵/逐页证据强度与问答模板写入 SKILL；新增页内数字回查（补 verify_sources 盲区）、`render.json`/`manifest.json` 诚实记录、以及损坏 pptx/页预算/听众差异/数字漂移测试。
