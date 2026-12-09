---
name: bio-mechanism-pathway-figure
description: >
  生物机制图与通路图（challenge-83d4f050）。从论文段落、数据库条目或通路注释中抽取
  实体（基因/蛋白/复合物/细胞类型/区室/代谢物）与关系（激活/抑制/结合/修饰/转运/转化），
  按确定性规则归一命名，生成 spec.json 与 source_material.txt，依次经
  verify_sources.py（来源锚定）→ render_schematic.py（可编辑 SVG/PNG/PDF）→
  validate_outputs.py --kind figure（机械 preflight）→ assemble_result.py（result.json），
  交付来源可追溯、可编辑、可复核的机制图/通路图。适用于线性、分支、反馈环与多区室
  （扁平图 + 区室节点 + 转运边）四类通路。
---

# 生物机制图与通路图（Bio Mechanism & Pathway Figure）

把一段机制/通路材料稳定转成「可编辑 SVG + 每条实体/关系可回溯」的矢量图。本 Skill
只对图形中的科学内容表达、布局、可编辑性和导出质量负责；不做统计推断、实验设计或论文写作。

## 适用条件

适用：
- 输入是机制描述、通路注释、图注或数据库条目，需要画成有向机制图/通路图；
- 需要同时交付可编辑源文件（SVG，文本保持 `<text>`）与位图/矢量导出件（PNG/PDF）；
- 需要逐条说明每个实体、每条边的来源，并机械复核图例与图面一致。

不适用（应明说并交给相邻课题）：
- 需要真实统计图（柱状/箱线/热图）→ 用 chart 类 Skill；
- 需要精确复刻某篇论文原图的版式或像素级外观；
- 输入没有方向信息、只有「A 与 B 相关」且无法从来源判定因果 → 见 Failure modes，
  不得猜方向。

## 输入与输出

### 输入
| 文件 | 必需 | 说明 |
|---|---|---|
| `source_material.txt` | 是 | 机制材料原文（论文段落/数据库条目/图注）。只写有来源的内容；材料不足时向用户索要，不脑补。 |
| `spec.json` | 是 | 实体、关系、图例、导出参数（结构见「spec.json 结构」）。 |
| `case.json`（官方运行时 `/input/case.json`） | 否 | 若含 `output_contract`，原样透传到 `result.json`；字段名以官方实际文件为准，本 Skill 不假设固定 schema。 |

### 输出（每个案例一个目录）
| 文件 | 生成者 | 说明 |
|---|---|---|
| `figure.svg` | render_schematic.py | 可编辑源文件；文字为 `<text>`（`svg.fonttype=none`） |
| `figure.png` | render_schematic.py | 300 DPI（spec 可改），含 pHYs |
| `figure.pdf` | render_schematic.py | 矢量 PDF，`%PDF` 头 + `%%EOF` 尾 |
| `provenance.json` | render_schematic.py | 实体/关系来源、spec 的 sha256、布局与渲染器 |
| `source_check.json` | verify_sources.py | 逐元素来源锚定结果，`all_anchored` |
| `preflight.json` | validate_outputs.py | 机械检查逐项 required/measured/pass + `all_pass` |
| `result.json` | assemble_result.py | `status` 由 preflight 与 source_check 决定，不手填 |

## Workflow

严格按序执行，任一步失败即停下修复，不带病渲染。

1. **落材料**：把输入材料保存为 `source_material.txt`（UTF-8）。只保留有来源依据的句子；
   每条事实标注来源（KEGG/Reactome/GO/UniProt/HGNC/DOI 或材料行号）。
2. **抽实体与关系**：按「实体抽取与命名规则」/「关系抽取与类型映射」的确定性规则生成 `spec.json`。实体 5–15 个、关系 5–20 条为宜；
   同一实体只建一个 `id`，别名写进 `label`。写完后先按「Validation」的语义自检规则自查（`tests/run_tests.py`
   的 `semantic_checks` 可直接复用）。
3. **来源锚定**：`python scripts/verify_sources.py <spec.json> <source_material.txt> <outdir>`
   → 产出 `source_check.json`。`all_anchored` 必须为 `true`，否则回到第 2 步修来源，**不渲染**。
4. **渲染**：`python scripts/render_schematic.py <spec.json> <outdir>`
   → `figure.svg` / `figure.png` / `figure.pdf` / `provenance.json`。
   若拓扑含环（反馈环），改用同一目录树下的包装器
   `python render_mechanism.py <spec.json> <outdir>`：它仍调用 `render_schematic.render`
   的同一代码路径，只修正两处共享渲染器的布局缺陷（见「Failure modes」的「已知差异」），
   并在 `provenance.json` 写入 `layout` 与 `edge_trim` 字段。DAG 可直接用 `render_schematic.py`。
5. **机械校验**：`python scripts/validate_outputs.py <spec.json> <outdir> --kind figure --preflight <outdir>/preflight.json`
   → `preflight.json`。`all_pass` 必须为 `true`；失败项按「Validation」修复后重跑第 4 步。
6. **组装状态**：`python scripts/assemble_result.py <spec.json> <outdir> [--contract <case.json>]`
   → `result.json`。`status` 只由 `all_pass` 与 `all_anchored` 决定；不得手写 `result.json`。
7. **自查**：`python tests/run_tests.py` 跑 17 项回归（V2 夹具 + 新夹具 + 负例 + 损坏产物 +
   多任务连续 + 语义区分 + 包体约束 + 可复现性 + 改标签重导），输出 `tests/test_v3_output.txt`。

命令行（以下假定 cwd = 本 Skill 根目录；否则把 `scripts/...`、`render_mechanism.py`
换成绝对路径）：

```bash
python scripts/verify_sources.py  spec.json source_material.txt out/
python render_mechanism.py        spec.json out/          # 有环；DAG 用 scripts/render_schematic.py
python scripts/validate_outputs.py spec.json out/ --kind figure --preflight out/preflight.json
python scripts/assemble_result.py spec.json out/
```

## 实体抽取与命名规则（规则即归一，无内置词典）

`kind` 只允许 `gene / protein / complex / cell / compartment / component` 六类，对应
`fig_common.KIND_COLOR/KIND_EDGE` 的填充色与描边色。

- **基因 vs 蛋白**：人源基因用 HGNC 官方符号全大写（`TGFB1`），`label` 带「基因」；
  蛋白用 UniProt 推荐名/官方符号，`label` 带「蛋白」。同一符号既可指基因又可指蛋白时
  （如 `NFE2L2`），必须建两个实体并分别标注，不能混用。
- **复合物/区室/细胞/代谢物**：`label` 分别带「复合物」/「区室」/「细胞」标注；
  代谢物/小分子用 `component`，建议写「代谢物」。
- **物种前缀**：跨物种材料必须带 `HSA:`/`MUS:`/`RAT:`/`DROME:` 等前缀；同一张图只允许
  一个物种。区室等通用节点不加前缀。
- **别名归一**：同一实体只建一个 `id`；别名写进 `label`（如 `SMAD2/3`、`NFE2L2/NRF2`）。
- **明确的限制**：本 Skill **没有内置 HGNC/UniProt/别名/同义词词典**，归一完全靠上述
  书写规则 + 人工/LLM 判定；`verify_sources.py` 只检查来源字符串能否在材料中锚定，
  不检查命名是否官方、不检查同义名是否漏并。需要词典级消歧时，把词表作为外部资源接入，
  不要假装本 Skill 已具备。
- 每个实体：`{"id","label","kind","source"}`；`id` 唯一、稳定、仅 `[A-Za-z0-9_.-]`；
  `source` 不得为空或 `UNSPECIFIED`。

## 关系抽取与类型映射

每条关系是从 `from` 到 `to` 的**有向边**：先定因果/流向，再定类型。

| 材料措辞（示例） | 规范 type | 视觉 |
|---|---|---|
| activates / promotes / increases / upregulates / 激活 / 促进 | `activates` | 绿色实线箭头 |
| inhibits / suppresses / decreases / blocks / 抑制 / 阻断 | `inhibits` | 红色实线短杠（bar） |
| binds / interacts / associates / 结合 | `binds` | 灰色实线，无端点 |
| phosphorylates / 磷酸化 | `phosphorylates` | 紫色虚线箭头 |
| modifies / ubiquitinates / 泛素化 / 一般修饰 | `modifies` | 紫色虚线箭头 |
| transports / translocates / 转运 / 转位 | `transports` | 青色点线箭头 |
| leads_to / converts_to / produces / 转化 / 流向 | `leads_to` / `converts_to` | 深灰实线箭头 |

规则：
- 一条边只表达一种语义；「A 磷酸化 B 并抑制 B」应画 `phosphorylates`（修饰）与
  `inhibits`（功能后果）两条边，或在材料允许时只画更接近证据的那一条，并在 `source` 说明。
- 抑制边务必核对箭头起止；**绝不**把 `inhibits` 落到绿色箭头。
- 禁止空 `type`、禁止引用缺失实体、禁止自环（`from == to`）。
- `legend` 的键集合必须**等于**图面实际用到的 `type` 集合（无缺失、无多余）。

## spec.json 结构

```json
{
  "case_id": "case_example",
  "title": "图题（人源 HSA）",
  "entities": [
    {"id": "LIG_A", "label": "HSA:A 配体（蛋白）", "kind": "protein",
     "source": "UniProt P00000 (A)"}
  ],
  "relationships": [
    {"from": "LIG_A", "to": "REC_B", "type": "binds", "source": "KEGG hsa00000 ..."}
  ],
  "legend": {"binds": "结合", "activates": "激活"},
  "export": {"width_in": 9.0, "height_in": 5.0, "dpi": 300}
}
```

布局经验（共享渲染器是固定网格/spring，不能自由摆位）：
- DAG：层数 = 最长链节点数；画布宽 ≈ 层数 × 2.0 英寸，否则相邻层节点框会重叠；
- 有环：节点 ≤ 6 个、标签尽量短；spring 布局 `seed=42` 可复现；
- 节点顺序会影响 spring 初值，从而影响布局；`tests/run_tests.py` 的
  `layout_metrics()` 会统计「边穿过无关节点」的条数，新案例应为 0。

## 视觉语法（fig_common.REL_STYLE，只读常量）

| type | 线型 | 颜色 | 端点 |
|---|---|---|---|
| activates | 实线 | `#2e7d32` 绿 | 箭头 |
| inhibits | 实线 | `#c62828` 红 | 短杠 bar |
| binds | 实线 | `#455a64` 灰 | 无 |
| phosphorylates / modifies | 虚线 | `#6a1b9a` 紫 | 箭头 |
| transports | 点线 | `#00695c` 青 | 箭头 |
| leads_to / converts_to | 实线 | `#37474f` 深灰 | 箭头 |

节点填充/描边编码实体类别（`KIND_COLOR/KIND_EDGE`）；图内图例只画**关系类型**，
类别配色以本表 + `fig_common` 常量为准（共享渲染器不生成类别图例，这是已知限制）。

## 最小调用示例（示例（synthetic），不是正式案例结果）

> **示例（synthetic）**：下面 3 个实体、2 条边是人为构造的最小输入，仅用于说明接口与
> 完整流程；它不是官方案例，也不代表任何真实通路结论。运行后得到的
> `figure.svg/png/pdf` 是**示例产物**，不要放进 `skill/`。

`example_spec.json`：

```json
{
  "case_id": "example_synthetic",
  "title": "示例（synthetic）：A→B→C",
  "entities": [
    {"id": "A", "label": "HSA:A 蛋白（蛋白）", "kind": "protein", "source": "SYNTHETIC example, no biological claim"},
    {"id": "B", "label": "HSA:B 蛋白（蛋白）", "kind": "protein", "source": "SYNTHETIC example, no biological claim"},
    {"id": "C", "label": "HSA:C 靶基因（基因）", "kind": "gene", "source": "SYNTHETIC example, no biological claim"}
  ],
  "relationships": [
    {"from": "A", "to": "B", "type": "activates", "source": "SYNTHETIC example, no biological claim"},
    {"from": "B", "to": "C", "type": "activates", "source": "SYNTHETIC example, no biological claim"}
  ],
  "legend": {"activates": "激活"},
  "export": {"width_in": 6.0, "height_in": 3.5, "dpi": 300}
}
```

`example_material.txt`：

```text
示例（synthetic）材料（SYNTHETIC example, no biological claim）：A 激活 B，B 激活 C。
仅用于演示接口，不构成任何生物学结论，也不代表任何真实通路。
```

调用与预期结果：

```bash
mkdir -p /tmp/example_out
python scripts/verify_sources.py  example_spec.json example_material.txt /tmp/example_out
python scripts/render_schematic.py example_spec.json /tmp/example_out
python scripts/validate_outputs.py example_spec.json /tmp/example_out --kind figure \
       --preflight /tmp/example_out/preflight.json
python scripts/assemble_result.py  example_spec.json /tmp/example_out
```

预期（已实测，2026-12-09，matplotlib 3.8.2）：
`source_check.all_anchored=true`；`preflight.all_pass=true`（10 项）；
`result.json.status="complete"`，`files` 含 `figure.svg/png/pdf`、`provenance.json`、
`preflight.json`、`source_check.json`。3 实体 + 1 标题 + 1 图例 = SVG 中 5 个 `<text>`。

## Validation

自动（`tests/run_tests.py`，17 项，全部实测通过）：
- **语义自检**：`id` 唯一/合法字符；`label` 非空且带类别标注；同一图只允许一个物种前缀；
  `type` 合法非空；`from/to` 存在且非自环；`source` 非空且非 `UNSPECIFIED`；
  `legend` 键集合 = 图面 type 集合。
- **来源锚定**：`source_check.json.all_anchored=true`（按空白归一后的子串匹配；
  只证明「写了来源且能在材料中找到」，不证明科学正确）。
- **机械 preflight**：文件存在；SVG `<text>` 数 ≥ 实体数 + 标题 + 图例项；
  PNG DPI ≥ 请求值且 IEND 完整；PDF `%PDF` + `%%EOF` 完整；provenance 覆盖全部实体/关系；
  无 `UNSPECIFIED`。
- **布局**：有环图 `has_cycle=true`，节点坐标唯一、x/y 跨度 ≥0.5、最小成对距离 ≥0.4、
  边不穿过无关节点。
- **导出**：`figure.svg` 可直接在 Inkscape/Illustrator 中改字重导；PDF 为矢量；
  PNG 300 DPI。

人工（不可机械化，必须由人/评审完成）：
- 实体命名是否符合 HGNC/UniProt 官方符号（本 Skill 无词典，只能按规则书写）；
- 边的方向与因果是否符合来源语义（脚本只检查字符串锚定）；
- 区室位置是否符合生物学（本 Skill 只画「区室节点 + 转运边」，不画膜与包含关系）；
- 图面是否可读（节点是否过密、标签是否过长）。

## Failure modes

| 现象 | 根因 | 处置 |
|---|---|---|
| 同名基因/蛋白画混 | 一个符号建了一个实体 | 按 `kind` 拆成两个实体，label 分别带「基因」「蛋白」 |
| 箭头方向颠倒 | 先画线后想因果 | 先写 `from→to` 再选 `type`；抑制边核对 bar 在哪一端 |
| 有环图节点被画布裁切 / 边穿过节点 | 共享 `fig_common.positions()` 的 spring 分支只留 0.12 in 边距；`draw_edge` 固定 trim 0.34 in 小于节点半宽 | 用 `render_mechanism.py`（本 Skill 自带包装器，见下）；仍拥挤时减少节点/缩短标签/换实体顺序 |
| 来源凭空填写 | `source` 写了但材料没有 | `verify_sources.py` 在渲染前拦截（`all_anchored=false`），回到第 1 步补材料 |
| `result.json` 缺字段 | 手写 JSON | 一律用 `assemble_result.py` 组装 |
| 非法 JSON | 手改 spec 出错 | 入口脚本统一捕获，退出码 2，stderr 一行错误，无 traceback |
| 输出被截断/拷贝不完整 | 传输或磁盘问题 | `validate_outputs.py` 检查 PNG IEND、PDF %%EOF、SVG `<text>` 数，退出码 1 |
| 导出后中文变方框 | 运行环境无 CJK 字体 | 见「运行环境与依赖」：先用 font-discovery/`font_manager` 确认字体，再导出 |

**已知差异（相对共享脚本，必须如实告知）**：`scripts/` 是 `Shared_Skills` 10 个脚本的
逐字节副本（sha256 见 `references/package_manifest.md`）。共享 `fig_common.py` 的
① 有环 spring 布局无节点感知边距、② `draw_edge` 固定 trim=0.34 in（宽节点会把箭头/短杠
盖在框下）是 V2 已发现、但尚未合并进共享模块的两个缺陷。本 Skill 用同目录的
`render_mechanism.py` 在调用时修正这两点，**不修改**共享脚本；DAG 与图例/配色/来源逻辑
完全走共享代码。若平台后续修复了共享模块，可直接改用 `scripts/render_schematic.py`。

## Hard constraints

- **不把抑制画成激活**：`inhibits` 必须是红短杠，绝不落到绿箭头。
- **不编造实体、关系或数值**：每个实体/边都要有 `source`，且能在材料中锚定；
  图中不写表达量/显著性/置信度等数值，除非材料给出且 `verify_sources` 能锚定。
- **区室按生物学事实放置**：核内成分与胞质/膜成分不混层；本 Skill 用「扁平图 +
  `kind=compartment` 节点 + `transports` 边」表达跨区室事件，**不实现容器嵌套、不画膜**。
- **可编辑性**：`svg.fonttype=none`，文字保持 `<text>`；不得把文字转成路径。
- **状态诚实**：`result.json.status` 只由 preflight/anchoring 决定；材料缺失、无法判断、
  运行失败要分别写进 `limits`/`notes`，不得用 `complete` 掩盖。
- **不提交预制答案**：`skill/` 只放规则、脚本、参考文档；`works/` 的产物是运行结果，不放进 `skill/`。
- **官方隐藏案例/output_contract 未公开**：不得假设字段名或案例内容；`output_contract`
  只做透传，缺字段时如实留空。

## Budget

实测（2026-12-09，Python 3.11.9 / matplotlib 3.8.2，Windows）：

- **渲染**：单次 `render_schematic.py`/`render_mechanism.py` 0.9–2.5 s（300 DPI，3–40 节点）；
  单案例四步管线 2.5–3.5 s（含 4 个子进程）。
- **回归**：`tests/run_tests.py` 17 项约 35 s（含 V2 夹具、损坏产物、多任务、两次重复渲染）。
- **规模**：实体 5–15 个、关系 5–20 条为宜；DAG 层数 ≈ 最长链节点数，画布宽 ≈ 2.0 in × 层数；
  有环图节点 ≤6 个，超过后 spring 布局会拥挤。
- **重试**：通常 1–2 次 render→validate 往返（首次常见问题：画布宽度不足导致节点重叠、
  图例 type 与图面不一致）。
- **平台预算**：900 s 执行预算对 3 个案例的“渲染 + 校验 + 组装”有充足余量（每案例 <5 s）；
  64 次模型请求/16384 tokens 由 Agent 侧消耗，本 Skill 自身不发起模型调用。
- **文件预算**：≤50 个 UTF-8 文本文件、单文件 ≤500 KB、合计 ≤2 MB；本包 16 个文件，远低于
  三项上限（精确字节数见 `references/package_manifest.md`）。产物（PNG/PDF）只写 outdir，不写回 `skill/`。

## 运行环境与依赖（官方工具 vs 本地缺失，如实标注）

| 项 | 官方运行时 | 本次本地实测 | 本 Skill 的处理 |
|---|---|---|---|
| `font-discovery` | 平台 `resources` 列出（CH03 `challenge.json`） | **本地不存在该工具** | 用 `matplotlib.font_manager` 枚举字体；实测有 Microsoft YaHei / SimHei / Noto Sans SC，故中文可渲染。SKILL 不调用官方工具名，避免在无该工具时报错 |
| `office-renderer` | 平台 `resources` 列出 | **本地不存在** | 本课题交付 SVG/PNG/PDF，由 matplotlib 直接导出，不依赖 Office；PDF 预览即矢量件本身 |
| `scientific-python` | 平台提供 | 本地 Python 3.11.9 + matplotlib 3.8.2 + networkx 3.4.2 | 脚本只依赖 matplotlib / networkx / 标准库 |
| `pdf-text-tool` / `ocr-tool` | 平台提供 | 本地未使用 | 本 Skill 不解析 PDF 输入；若输入是 PDF，先由平台工具抽文本再落 `source_material.txt` |

依赖安装（若环境缺）：`pip install matplotlib networkx`。无需 python-pptx（本课题不用 PPT）。
字体：优先 CJK 字体（Microsoft YaHei / SimHei / Noto Sans CJK SC）；无 CJK 字体时中文会退化为方框，
必须先解决字体再导出。

## 版本与维护

- 版本：V3（2026-12-09）。前置：V2（`Bohrium_Round2/Challenge_03`），差异见交付目录
  `changelog_v2_v3.md`。
- 共享脚本：`Shared_Skills` 快照（10 个 `.py`，逐字节复制；快照时间与 sha256 见
  `references/package_manifest.md`）。
- 本 Skill 的边界：命名归一靠规则（无词典）、区室是扁平图、布局是固定网格/spring、
  图例只覆盖关系类型；这些限制在「实体抽取与命名规则」/「视觉语法」/「Failure modes」/「Hard constraints」已写明，不夸大能力。
- 维护入口：`tests/run_tests.py`（回归）、`tests/cases/`（夹具）、`works/`（运行产物）。
