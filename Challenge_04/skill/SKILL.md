---
name: experimental-apparatus-route-figure
description: 把实验装置清单/方法段落/技术路线转成可编辑矢量图：抽取实体（component/step/milestone，label 用原文拼写）与关系（flows_to/leads_to），逐条用原文子串锚定来源（verify_sources），渲染 SVG/PNG/PDF（render_schematic），过机械 preflight（validate_outputs），再由 assemble_result 生成 result.json。适用于 challenge-9034312d 的装置图、工艺流程图、物料流向图与技术路线图。
---

# 实验装置与技术路线图（challenge-9034312d）

把「装置清单 / 方法段落 / 技术路线」变成**可编辑、可追溯、可复核**的矢量图：
先抽出「实体—连接—步骤—流向」的结构化中间表示（`spec.json`），每条来源都用原文子串锚定，
再渲染 SVG/PNG/PDF，最后过机械 preflight 并集中组装 `result.json`。

- **适用**：装置连接图、工艺流程图（含分流/合流/回流）、技术路线图（阶段 + 里程碑）、物料/能量流向图。
- **不适用**：数据图表（用 challenge-1bd90d8a）、生物机制/通路图（challenge-83d4f050）、PPT（06/07/09）。
- **核心主张**：图画得「像」不算完成；**每个实体能回到原文、每条箭头方向成立、别人能打开并复跑**才算完成。

## 输入与输出

| 方向 | 内容 |
|---|---|
| 输入 | 1 份装置清单/方法段落/技术路线文本（`source_material.txt`，逐字）；1 份按其抽取的 `spec.json` |
| 中间产物 | `source_check.json`（来源锚定）、`provenance.json`（元素级来源 + spec 哈希） |
| 交付产物 | `figure.svg`（可编辑源）、`figure.png`（300 dpi 预览）、`figure.pdf`（矢量导出）、`preflight.json`（机械校验）、`result.json`（结构化结果，含 case_id/status/files/counts/verification） |

`result.json` **不要手写**：由 `assemble_result.py` 读取真实 `preflight.json` 与 `source_check.json` 生成，
`status` 只会是 `complete`（机械校验全过且来源全锚定）或 `partial`（附 `limits` 说明）。

## Workflow

固定顺序，**任何一步退出码非 0 就停下来定位原因**，不要带着错误继续：

```text
verify_sources.py  →  render_schematic.py  →  validate_outputs.py  →  assemble_result.py
   (来源锚定)            (渲染四件套)            (机械 preflight)        (result.json)
```

四步已封装成单入口 `run_pipeline.py`：**默认只用这一条命令**，它按上述顺序执行，
把每步返回码与耗时记入 `pipeline_report.json`，任一步异常写 `failure.json`，
并在能组装时仍写出 `result.json`（`status` 由 preflight 决定）。

```bash
python /skills/weekly-skill/scripts/run_pipeline.py \
  --spec /app/work/spec.json \
  --out /app/output \
  --material /app/work/source_material.txt \
  --contract /input/case.json \
  --mplrc /app/work/mplrc
```

退出码：`0` 全链完成；`1` 部分完成（已写 `result.json`，`status=partial`）；`2` 输入非法。
下面 §1–§4 是每一步的独立用法与判据，用于排错或分步复跑；参数与 `run_pipeline.py` 内部调用一致。

### 0. 路径约定与渲染环境（Linux 沙箱）

平台把本 Skill 安装到 `/skills/weekly-skill`，运行期输入 `/input/case.json` + `/input/task.md`，
中间件写 `/app/work`，交付写 `/app/output`。**本文件所有命令都用 POSIX 绝对路径**，不要改成
Windows 的 `out\` 形式——沙箱里 `out\` 会被当成文件名里带反斜杠的文件，产物不会落到 `/app/output`。

若 `/skills/weekly-skill` 不存在（本地复跑），把它替换成 `SKILL.md` 所在目录的绝对路径。

中文字体：用 Skill 自带脚本生成 rc 到工作目录，并用 `MPLCONFIGDIR` 指向它：

```bash
python /skills/weekly-skill/scripts/write_matplotlibrc.py --out /app/work/mplrc
export MPLCONFIGDIR=/app/work/mplrc
```

rc 由脚本生成而非随包携带：平台预检拒绝无扩展名资源（`unsupported Skill resource: matplotlibrc`）。
该步是**可选增强**：脚本不存在或执行失败时不要中断流程，直接跳过（matplotlib 用默认可选字体），
并在 `result.json.limits` 里如实写「未注入 CJK 回退链」。

字体回退链：`Microsoft YaHei → SimHei → Noto Sans CJK SC → Noto Sans SC → DejaVu Sans`。
matplotlib 3.x 不做逐字形回退，CJK 字体必须排在 DejaVu 之前；沙箱若一个 CJK 字体都没有，
按「Failure modes」表如实记录，不要声称中文正常。

### 0b. 从 case.json 构建 spec.json（必须自己完成）

先读真实的 `/input/case.json` 与 `/input/task.md`，把案例材料**逐字**落到 `/app/work/source_material.txt`，
再抽取出 `/app/work/spec.json`：

| spec 字段 | 来源与要求 |
|---|---|
| `case_id` | 直接复制 `case.json` 的 `case_id`（没有则用 `case.json` 的文件名主干），不得改写 |
| `output_contract` | `case.json` 里有什么键就复制什么键，不新增、不改名、不臆造 |
| `entities[]` | `id`（自定义短 id）、`kind`（`component`/`step`/`milestone`）、`label`（**原文拼写**）、`source`（原文连续子串） |
| `relationships[]` | `from`/`to` 必须是已定义实体 id；`type` 取 `flows_to`/`leads_to`/`next_step`；`source` 同上 |
| `legend` | 每种 `type` 一句图例说明 |
| `export` | `width_in` ≥ 层数 × (最大框宽 + 0.15)，`height_in` 按单元数，`dpi` 300 |

拿不准的关系不要补：宁可少一条箭头并在 `limits` 里说明，也不要写出没有原文依据的连接。

### 1. verify_sources —— 来源锚定

```bash
python /skills/weekly-skill/scripts/verify_sources.py \
  /app/work/spec.json /app/work/source_material.txt /app/output
```

- 逐条检查每个 entity / relationship 的 `source`：非空、非 `UNSPECIFIED`，且（去空白后）是原文的**连续子串**。
- 产出 `/app/output/source_check.json`：`all_anchored`、`n_problems`、`problems`。
- 退出码：`0` 全部锚定；`1` 存在锚定失败（`source not found in material`）；`2` 输入非法（坏 JSON/缺文件）。

### 2. render_schematic —— 渲染可编辑图

```bash
python /skills/weekly-skill/scripts/render_schematic.py /app/work/spec.json /app/output
```

- 产出 `figure.svg`（文字为可编辑 `<text>`）、`figure.png`（按 `export.dpi`）、`figure.pdf`、`provenance.json`。
- 布局：无环走确定性分层（左→右）；含反馈环自动切 `networkx.spring_layout(seed=42)`（可复现）。
- 退出码：`0` 成功；`2` 规格错误（`entities` 为空、id 重复、relationship 引用未知 id、坏 JSON/缺文件）。

### 3. validate_outputs —— 机械 preflight

```bash
python /skills/weekly-skill/scripts/validate_outputs.py \
  /app/work/spec.json /app/output --kind figure --preflight /app/output/preflight.json
```

检查（全部读**实际文件**，不做语义判断）：

| # | 检查 | 判据 |
|---|---|---|
| 1–4 | `figure.svg/png/pdf`、`provenance.json` 存在且非空 | `isfile` 且字节数 > 0 |
| 5 | SVG 每个实体/标题/图例都有可编辑文字 | `<text>` 数 ≥ 实体数 + 标题 + 图例类型数 |
| 6 | PNG DPI ≥ 请求值 | 读 `pHYs` 块 |
| 7 | PNG 结构完整 | 签名 + 块长度 + `IEND` |
| 8 | PDF 结构完整 | `%PDF` 头 + 尾部 `%%EOF` |
| 9 | provenance 覆盖全部实体与关系 | 条数逐一相等 |
| 10 | 无 `UNSPECIFIED` 来源 | 计数为 0 |

退出码：`0` 全过；`1` 任一项失败；`2` 输入非法。

### 4. assemble_result —— 集中组装结果

```bash
python /skills/weekly-skill/scripts/assemble_result.py \
  /app/work/spec.json /app/output --contract /input/case.json
```

- 读取真实 `preflight.json` 决定 `status`（`complete`/`partial`），汇总 `files`、`counts`、`verification`，
  **透传 `case.json` 的 `output_contract`**（`--contract` 指向原文件，避免手工抄写漏字段），并附 `source_anchoring` 摘要。
- 产出 `/app/output/result.json`。**禁止手写**；`partial` 时自动带 `limits` 字段。

### 5. 交付自检（提交前逐项确认真实文件）

- `/app/output/` 下必须有：`figure.svg`、`figure.png`、`figure.pdf`、`provenance.json`、
  `source_check.json`、`preflight.json`、`result.json`；缺任何一个都不算完成。
- `result.json` 的 `case_id` 与 `/input/case.json` 一致；`output_contract` 的键完整。
- 若某步失败：保留已生成的产物与 `failure.json`（rc + stderr），在 `result.json` 里如实写 `partial` + `limits`，
  不要用占位图或手写 JSON 冒充完成。

## 数据契约（spec.json）

```json
{
  "case_id": "membrane_apparatus",
  "title": "图题（可为中文）",
  "source_text": "与 source_material.txt 一致的原文（仅作可读备份）",
  "n_entities": 5,
  "n_relationships": 4,
  "entities": [
    {"id": "feed_tank", "kind": "component", "label": "原料液储罐", "source": "原料液储罐(1)"}
  ],
  "relationships": [
    {"from": "feed_tank", "to": "pump", "type": "flows_to", "source": "原料液储罐(1)经进料管线进入蠕动泵(2)"}
  ],
  "legend": {"flows_to": "物料/接口流向"},
  "export": {"width_in": 9.0, "height_in": 4.6, "dpi": 300},
  "output_contract": {"editable_source": "figure.svg", "exports": ["figure.pdf", "figure.png"]}
}
```

- `kind` 只有 `component` / `step` / `milestone`；`type` 只有 `flows_to` / `leads_to`。
- `label` 用原文拼写；`id` 用稳定英文标识。
- `n_entities` / `n_relationships` 是声明数，测试会用实际渲染交叉核对，防止手填漂移。
- 抽取与方向规则详见 `references/relationship_grammar.md`。

## Validation

交付前逐项确认（括号内为机械证据）：

1. **来源可锚定**：`source_check.json.all_anchored == true` 且 `n_problems == 0`。
2. **实体与清单一致**：`n_entities`/`n_relationships` 与原文清单逐项对齐，且等于实际渲染数（`provenance.json`、render stdout）。
3. **方向正确**：每条 `flows_to`/`leads_to` 的上游=from、下游=to；分流（一出多）、合流（多入一）、回流（环）逐条核对原文。
4. **步骤编号与正文一致**：`label` 保留原文编号（①②③ / 1. / 步骤1），编号连续、出现顺序与正文一致、链条 `step_i→step_{i+1}` 完整。
5. **产物可编辑**：SVG 含每个标签的 `<text>`、无 `<image>` 位图；PDF 单页且页面尺寸=画布；字体已嵌入。
6. **机械校验**：`preflight.json.all_pass == true`，`result.json.status == "complete"`。
7. **可复核**：`provenance.json.spec_sha256` 与 spec 重算值一致；`result.json.files` 列出全部产物。

## Failure modes

| 现象 | 原因 | 处理 |
|---|---|---|
| `source not found in material`（rc=1） | source 是「据经验…」等原文没有的句子 | 回到原文找原句；找不到就不画该关系/实体 |
| `missing/UNSPECIFIED source`（rc=1） | 漏填 source | 补原文连续子串 |
| `relationship references unknown entity id`（rc=2） | 关系指向被漏抽的部件（或 id 拼错） | 补 entity 或修正 id；**不要**删掉关系来「过校验」 |
| `spec.entities is empty`（rc=2） | 没有抽到实体 | 重读装置清单 |
| `invalid input: Expecting value...`（rc=2） | spec.json 非法/截断 | 修 JSON；脚本不会打印 traceback |
| `SVG has editable <text>` 失败 | 文字被转成路径/位图 | 确认 `svg.fonttype=none`，不要 flatten |
| `PNG/PDF structurally complete` 失败 | 导出被截断/写盘中断 | 重新渲染；不要把半截文件当成品 |
| `PDF has no %%EOF` | 复制/传输截断 | 重新导出并复跑 validate |
| 图例颜色与线型不一致 | 自造图例 | 图例只列实际用到的 type，由渲染器统一取色 |
| 中文变方框 | 字体未命中/未嵌入 | 检查 `MPLCONFIGDIR` 与 `matplotlibrc`；用 PyMuPDF 预览 PDF 目视确认 |
| 有环图节点框被裁 | spring 布局未预留节点框边距（共享渲染器已知限制） | 见「已知限制」；必要时导出 SVG 后手工挪动 2–3 个节点 |
| `run_pipeline` 报 `material empty` | 材料文本没落盘或为空 | 共享模块 `verify_sources` 在空材料上会**真空通过**（`all_anchored=True`），`run_pipeline` 已拦截为 `partial`；此时必须补回原文，不能当作完成 |

## Hard constraints

- **不凭空补齐管路/接口**：正文没写的连接一律不画；宁少勿多。
- **不反向**：箭头必须与「进出/上下/先后/分流/合流/回流」一致。
- **不改写原文**：`label` 逐字；编号、名称、数量不增删改。
- **source 必须可锚定**：每条来源都是 `source_material.txt` 的连续子串。
- **不手写 result.json**：一律由 `assemble_result.py` 生成。
- **不修改 `scripts/` 中的共享模块**：`verify_sources`、`render_schematic`、`validate_outputs`、`assemble_result`、`fig_common`、`extract_pdf` 与共享模块逐字节一致；本题专用逻辑只放在 `run_pipeline.py` 与 `write_matplotlibrc.py`（校验见 `tests/`）。
- **正式产物不进 `skill/`**：`skill/` 只放 SKILL.md、脚本、配置与参考文档；示例必须标注「示例（synthetic）」。
- **必须真实运行**：提交前跑 `python tests/run_tests.py`，保留真实输出。

## Budget

官方单次执行预算（题面）：**64 model requests / 900 秒 / 单响应 16384 token**。本 Skill 的机械部分开销：

| 项 | 实测/建议 |
|---|---|
| 单案例全管线 | 约 5–7 秒（render 1.6–2.8 秒，每个脚本启动约 1 秒；实测 8 实体案例 7.1 秒） |
| 实体规模 | 建议 ≤ 20 个实体、≤ 30 条关系；分层布局在 6–8 层内可读性最佳 |
| 画布 | 7–10 in 宽，300 dpi；PNG 单张约 100–300 KB |
| 输出体积 | 每个正向案例 7 个文件，约 90–150 KB（PDF 约 30 KB，PNG 约 60–120 KB） |
| 人工核对 | 重点：接口对应、方向（分流/合流/回流）、步骤编号、来源引用；机械项交给脚本 |
| 包体 | 见下节实测，远低于官方 50 文件 / 500KB / 2MB 限制 |

## 最小调用示例（示例（synthetic））

> **示例（synthetic）**：以下文本与图均为合成的示意输入，仅用于说明接口与调用顺序，
> **不是任何正式案例结果**，也不得当作预制答案提交。

输入 `demo_material.txt`（合成）：

```text
示例装置：储液瓶(1)、蠕动泵(2)、膜组件(3)。储液瓶(1)出口接蠕动泵(2)；蠕动泵(2)出口接膜组件(3)进料口。
```

输入 `demo_spec.json`（合成，3 实体 / 2 关系）：

```json
{
  "case_id": "demo_synthetic",
  "title": "示例（synthetic）：三部件流向",
  "n_entities": 3,
  "n_relationships": 2,
  "entities": [
    {"id": "bottle", "kind": "component", "label": "储液瓶", "source": "储液瓶(1)"},
    {"id": "pump", "kind": "component", "label": "蠕动泵", "source": "蠕动泵(2)"},
    {"id": "module", "kind": "component", "label": "膜组件", "source": "膜组件(3)"}
  ],
  "relationships": [
    {"from": "bottle", "to": "pump", "type": "flows_to", "source": "储液瓶(1)出口接蠕动泵(2)"},
    {"from": "pump", "to": "module", "type": "flows_to", "source": "蠕动泵(2)出口接膜组件(3)进料口"}
  ],
  "legend": {"flows_to": "物料/接口流向"},
  "export": {"width_in": 7.0, "height_in": 3.6, "dpi": 300}
}
```

调用（示例，synthetic；`$SKILL` 为 `/skills/weekly-skill`）：

```bash
# 主入口：一条命令跑完四步
python $SKILL/scripts/run_pipeline.py \
  --spec demo_spec.json --material demo_material.txt --out /tmp/demo_out

# 分步等价写法（排错时用）
python $SKILL/scripts/verify_sources.py   demo_spec.json demo_material.txt /tmp/demo_out
python $SKILL/scripts/render_schematic.py demo_spec.json /tmp/demo_out
python $SKILL/scripts/validate_outputs.py demo_spec.json /tmp/demo_out --kind figure --preflight /tmp/demo_out/preflight.json
python $SKILL/scripts/assemble_result.py  demo_spec.json /tmp/demo_out
```

示意输出（运行后实际得到，此处只列文件名与预期状态）：

```text
/tmp/demo_out/source_check.json   all_anchored=true, n_problems=0
/tmp/demo_out/figure.svg          可编辑 <text> × 5（3 实体 + 标题 + 图例）
/tmp/demo_out/figure.png          2100×1080 px @300 dpi
/tmp/demo_out/figure.pdf          504×259.2 pt，字体已嵌入
/tmp/demo_out/preflight.json      all_pass=true（10/10）
/tmp/demo_out/result.json         status=complete
/tmp/demo_out/pipeline_report.json  四步 rc 全 0，all_steps_ok=true
```

（`figure.pdf` 的尺寸按 7.0×3.6 in 计算为 504×259.2 pt。示例仅用于说明接口，不构成对任何真实案例的结论。）

## 官方工具与本地实测

官方 `resources` 含 `font-discovery` 与 `office-renderer`（平台运行时提供）。**作者本机（Windows 10，Python 3.11.9）
实测两者均未安装**：`Get-Command font-discovery`、`Get-Command soffice` 无结果，`C:\Program Files\LibreOffice` 不存在。

在沙箱里用 POSIX 方式探测，不要把上面的 Windows 命令照抄进去：

```bash
command -v font-discovery || echo "font-discovery: absent"
command -v office-renderer || echo "office-renderer: absent"
command -v soffice || echo "soffice: absent"
```

因此：

- 字体发现用 `matplotlib.font_manager` 枚举（实测 `Microsoft YaHei` / `SimHei` / `Noto Sans SC` 可用）；
- 本题输出 SVG/PNG/PDF，不依赖 `office-renderer`；如需 PPTX 预览，应在平台侧调用它；
- PDF 目视核对用 PyMuPDF 渲染，结构检查用 pypdf / `fig_common.pdf_integrity`。

详见 `references/export_and_fonts.md`。

## 包体实测（官方限制：≤50 个 UTF-8 文本文件 / 单文件 ≤500KB / 合计 ≤2MB / 无 symlink）

实测（2026-12-09，`python tests/run_tests.py` 的 `package_audit` 块）：

| 指标 | 实测 | 限制 | 结论 |
|---|---|---|---|
| 文本文件数 | 11 | ≤ 50 | 通过（22%） |
| 合计 | 77,419 B = 75.6 KB（约占上限 3.7%） | ≤ 2,097,152 B | 通过 |
| 最大单文件 | `SKILL.md` 21,667 B（约占单文件上限 4.2%） | ≤ 512,000 B | 通过 |
| symlink | 0 | 0 | 通过 |
| 非 UTF-8 | 0 | 0 | 通过 |
| 图形产物（png/pdf/svg） | 0 | 0（正式产物不得入 skill/） | 通过 |

（精确字节以 `tests/test_v3_output.txt` 的 `package_audit` 行为准；本表为同一命令的实测快照。）

## 已知限制（如实披露）

1. **有环布局的边界裁剪（未修复）**：含反馈环时改用 `spring_layout`，共享渲染器只保证**节点中心**落在画布内，
   **没有给节点框预留边距**。实测：V2 回归 `case_flow_branch` 有 3/5 个节点框越界，最大 0.32 in；
   V3 `membrane_recycle` 有 3/5 个越界，最大 0.375 in，且底部节点与图例重叠（见 `tests/_work/membrane_recycle/figure.png`）。
   V2 报告称「轻微裁剪」，实测并非轻微。V3 **未修改共享脚本**（要求逐字节一致），只披露并建议：
   含环图导出 SVG 后手工挪动 2–3 个节点，或拆成「主流程 DAG + 回流支路注释」。
2. **分层布局的节点框重叠（未修复）**：层间距 = `(画布宽 - 0.24) / 层数`，**不随节点框宽度自适应**；
   层数多或 `label` 长时相邻节点框互相压住。实测 V2 回归 `case_step_number`（8 in 宽 / 6 层）：
   间距 1.29 in、框宽 1.90 in，**重叠 0.61 in**，最大重叠面积 0.255 in²；V2 `case_route` 也有 0.2 in 级重叠。
   V3 的 works 夹具通过「画布宽 ≈ 1.7 × 层数」控制（`photocatalysis_route` 6 层 / 10 in，重叠 0），
   但渲染器本身没有换行/自适应。规避：按 `画布宽 ≥ 层数 × (最大框宽 + 0.15)` 设置 `export.width_in`，或拆分子图。
3. **布局是流向图，不是按物理尺寸的装配图**：原文「置于下方 / 固定于」这类空间关系不画箭头、也不保证上下方位与实物一致。
4. **机械校验不判科学正确性**：`preflight` 只看文件/文本/DPI/结构/覆盖；方向与语义由案例级测试与人工核对。
5. **PDF 文本不可靠抽取**：matplotlib Type3 子集导致 `pypdf.extract_text()` 为字形编码，中文正确性须目视 PDF 预览。
6. **未在官方隐藏案例上运行**：官方 3 个固定案例的 `case.json` 与 `output_contract` 未公开，本 Skill 只在自建夹具与 V2 回归夹具上实测。

## 目录结构（本 Skill）

```text
SKILL.md                            本入口（用途/调用/异常/预算）
references/relationship_grammar.md  实体/关系/方向/分流合流回流规则
references/export_and_fonts.md      导出参数、字体、官方工具本地实测
scripts/run_pipeline.py             单入口：verify → render → validate → assemble（主入口）
scripts/write_matplotlibrc.py       生成中文字体回退 rc（经 MPLCONFIGDIR 注入）
scripts/                            6 个共享模块（逐字节复制，不修改）
  verify_sources.py                 来源锚定
  render_schematic.py               渲染 SVG/PNG/PDF + provenance
  validate_outputs.py               机械 preflight
  assemble_result.py                result.json 组装
  fig_common.py                     布局/图元/导出检查的共享实现
  extract_pdf.py                    PDF 材料转文本（案例材料为 PDF 时使用）
```

重构说明：同族的 `build_pptx.py`、`render_abstract.py`、`render_chart.py`、`inspect_template.py`
本题图管线从不调用，已从包内移除，避免评审误判为「声明了却没用到」的能力；共享 6 个模块
保持与 `Shared_Skills` 逐字节一致，未做本地改动。

正式案例产物在仓库的 `works/`（本地证据），测试夹具在 `tests/`；**两者都不进入上传的 skill 包**。

## 版本与维护

- 版本：V3（2026-12-09）。相对 V2 的改动见 `../changelog_v2_v3.md`。
- 维护要点：升级共享脚本后必须重跑 `tests/run_tests.py` 与 `tests/build_works.py`，
  并确认 `scripts/` 与 `Shared_Skills/` 逐字节一致（`package_audit` 会检查）。
- 复跑入口：`python tests/run_tests.py`（自测）、`python tests/build_works.py`（重建 works）。
