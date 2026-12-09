# V2 → V3 变更记录（changelog_v2_v3.md）

- V2 路径：`bohrium/Bohrium_Round2/Challenge_03/`
- V3 路径：`bohrium/Bohrium_Final_Submission/Challenge_03/`
- 变更日期：2026-12-09
- 共享脚本快照：`bohrium/Bohrium_Final_Submission/Shared_Skills/`，2026-12-09 15:19（UTC+8）

## 1. 结构性变更（必须项）

| # | 变更 | V2 | V3 | 原因 |
|---|---|---|---|---|
| 1 | SKILL.md 流程标题 | `## Pipeline（严格按序…）` | **`## Workflow`**（下接一句“严格按序执行…”） | V3 交付要求：必须有 `## Workflow`，不能用 Pipeline 替代 |
| 2 | 必备章节 | 有 Validation / Failure modes / Hard constraints / Budget | 保留四节（标题逐字对齐）并补「适用条件」「输入与输出」「运行环境与依赖」「版本与维护」 | 让 Agent 能按说明独立调用 |
| 3 | Workflow 步骤 | 读材料→抽取→verify→render→validate→assemble→回归 | 同一条链，明确写成 **verify_sources → render_schematic → validate_outputs → assemble_result**，并标注有环时经 `render_mechanism.py` 调用同一渲染器 | 与交付要求逐字对齐 |
| 4 | 最小调用示例 | 无 | 「最小调用示例（示例（synthetic））」+ `references/example_synthetic_spec.json` / `_material.txt`；实测 `status=complete`、preflight 10/10 | 交付要求：至少一组输入/调用/示意输出，且标明示例 |
| 5 | skill/ 内容 | 无独立 skill 目录（脚本在 `scripts/`，产物在 `example_output/`） | `skill/` 只放规则/脚本/参考文档；**无任何 png/pdf/svg/pptx**；产物全部在 `works/` | 正式产物不得放入 skill/ |
| 6 | 脚本来源 | V2 本地脚本（部分被改过：`fig_common.py` 12,975 B 含有环 padding） | `skill/scripts/` 为 `Shared_Skills` 10 个 `.py` 的**逐字节副本**；sha256 全部一致 | 消除与共享模块的 drift |
| 7 | 渲染入口 | `scripts/render_schematic.py` | `scripts/render_schematic.py`（DAG）或 `render_mechanism.py`（有环/统一入口，包装同一 `render()`） | 共享 `fig_common` 未含 V2 的两处修正，见本文第 2 节 |

## 2. 共享脚本差异（V2 本地 vs V3 共享快照）

| 文件 | V2 本地字节 | V3 共享字节 | 差异要点 |
|---|---:|---:|---|
| `fig_common.py` | 12,975 | 14,590 | 共享版本新增 `png_integrity()`、`pdf_integrity()`；**未合并** V2 的有环节点边距修正（V3 由 `render_mechanism.py` 在调用时补） |
| `validate_outputs.py` | 6,294 | 9,723 | 新增 PNG/PDF 结构完整性、四要素角色检查、异常捕获（非法 JSON → rc=2） |
| `verify_sources.py` | 2,962 | 4,767 | 新增 `--strict-numbers` 与 panel 数值锚定报告；`os.makedirs(outdir)` |
| `assemble_result.py` | 3,311 | 4,179 | 新增 `layout`、`roles`、`truncated_panels` 字段与 notes |
| `render_schematic.py` | 2,474 | 2,692 | 新增顶层 `JSONDecodeError/UnicodeDecodeError/FileNotFoundError` 捕获（rc=2，无 traceback） |
| `render_abstract.py` | 4,621 | 8,499 | 共享模块在 15:14 更新（本题不调用） |
| `build_pptx.py` | 4,086 | 4,304 | 本题不调用 |
| `extract_pdf.py` | 1,833 | 2,051 | 本题不调用 |
| `inspect_template.py` | 2,352 | 2,570 | 本题不调用 |
| `render_chart.py` | 5,205 | 5,423 | 本题不调用 |

**V2 的两处渲染缺陷与 V3 的处理**（这是 V3 唯一偏离“纯共享脚本”的地方，已在 `SKILL.md`「Failure modes」写明）：

1. 有环 spring 布局把坐标映射到 `[0.12, canvas-0.12]`，固定尺寸节点框（最宽 1.9 in）会被画布裁切。
   V2 改过本地 `fig_common.positions()`；V3 不改共享脚本，改由 `render_mechanism.py` 在调用时
   把有环坐标重映射到「标签感知」的边距内。
2. `draw_edge()` 固定 `trim=0.34 in`，小于宽节点半宽（≈0.95 in），箭头/抑制短杠被节点框盖住，
   读者只看到两框之间一小段线。V3 包装器把每条边裁剪到实际节点框边界，端点在框外可见。

两处修正只影响几何，不改变颜色/线型/端点语义、来源逻辑、图例逻辑。

## 3. 夹具变更（新基因/蛋白/通路）

| V2 夹具 | 内容 | V3 处理 |
|---|---|---|
| `case_mechanism` | EGF/EGFR/MAPK1/FOS/CCND1/DUSP1/细胞核 | 保留为 **legacy 回归**（`tests/legacy_v2/`），不参与新案例 |
| `case_pathway` | 糖酵解线性通路 | 同上 |
| `case_feedback` | MAPK 级联，ERK⊣RAF1 | 同上（V3 回归含负反馈环 T03） |
| `case_multi_compartment` | 胰岛素/INSR/AKT1/FOXO1/GLUT4 | 同上 |
| `case_bad`（空 type+缺失实体） | — | 拆成两个 V3 负例：`case_reject_missing_entity`（结构性）、`case_bad_source`（来源不可锚定） |

V3 新夹具（全部与 V2 的基因/蛋白/通路不同）：

| 新案例 | 通路 | 实体（基因/蛋白） | 关系类型 |
|---|---|---|---|
| `case_tgfb_smad` | TGF-β/SMAD（KEGG hsa04350） | TGFB1、TGFBR2、TGFBR1、SMAD2/3、SMAD4、SKI、SNAI1 | binds, phosphorylates, activates, inhibits |
| `case_jak_stat_feedback` | IFN-γ/JAK-STAT + SOCS1 负反馈（KEGG hsa04630） | IFNG、IFNGR1、JAK1、STAT1、SOCS1 | binds, activates, phosphorylates, inhibits |
| `case_nrf2_keap1` | KEAP1–NFE2L2 抗氧化（Reactome R-HSA-9755511） | ROS、KEAP1、CUL3、NFE2L2、细胞核、HMOX1、NQO1 | inhibits, binds, modifies, transports, activates |
| `case_reject_missing_entity` | 负例（缺失实体） | NFE2L2、HMOX1 | —（故意失败） |

## 4. 产物结构变更

V2 的 `example_output/<case>/` 只有 6 个文件（figure×3、provenance、preflight、result、source_check）。
V3 的 `works/<case>/` 增加：

- `spec.json`（输入快照）、`source_material.txt`（材料快照）、`run.log`（四条命令 + 退出码 +
  spec sha256 + 锚定统计）；
- `result.json` 新增 `layout`、`roles`、`truncated_panels`（来自新版 `assemble_result.py`）；
- 负例目录保留 `preflight.json`（0/10）、`result.json`（partial）、`source_check.json`（锚定通过），
  证明“拒绝发生在渲染前”，而不是静默丢图。

## 5. 测试变更（6 项 → 17 项）

| V2 | V3 | 说明 |
|---|---|---|
| 4 正向 + 2 负向（共 6） | T01–T07 端到端（4 legacy + 3 new），T08–T17 异常/边界 | — |
| 无损坏产物测试 | **T11** 截断 SVG / 截断 PDF → rc=1 | 覆盖 PNG IEND、PDF %%EOF |
| 负向 `case_bad` 混装两类错误 | **T09** 缺 entities；**T10** 引用缺失实体 | 两类错误分开断言 |
| 无多任务连续 | **T12** 同进程 3 次渲染，检查 provenance.case_id | 防状态泄漏 |
| 无语义区分 | **T13** 5 种 type 指纹 + SVG 颜色 + legend 一致性 | 抑制/激活/结合/修饰/转运 |
| 无包体约束 | **T15** ≤50 文件 / ≤500KB / ≤2MB / UTF-8 / 无 symlink / 无产物 | Harbor contract |
| 无复现测试 | **T16** 归一化时间戳/随机 id 后 SVG 一致 | matplotlib 会写 `<dc:date>` 与随机 id |
| 无编辑测试 | **T17** 改标签 → 重导 → 新文本/PNG/PDF/哈希 | source-preserving edit |

## 6. 明确未改/未做（与 V2 相同或更诚实的限制）

- **命名归一仍无词典**：规则（HGNC 大写、UniProt 名、物种前缀、类别标注）仍是唯一手段；
  `verify_sources.py` 只做锚定，不做官方命名校验。
- **区室仍是扁平图**：`kind=compartment` 节点 + `transports` 边，不实现容器嵌套/膜。
- **图例仍只覆盖关系类型**：类别配色只在 `SKILL.md`「视觉语法」的表中说明，图上没有类别图例。
- **无数值编码**：本批材料无表达量/显著性数值；`--strict-numbers` 只对 panel points 生效。
- **布局仍是固定网格/spring**：未实现自动避障；大图会拥挤；有环布局对实体顺序敏感。
- **官方隐藏案例/output_contract 未公开**：未假设字段名；`output_contract` 仅透传。
- **GITHUB_URL 未创建**：无公开仓库，不编造链接。

## 7. 复跑与验收

```bash
cd Bohrium_Final_Submission/Challenge_03
python tests/run_tests.py     # 17/17 PASS，32.2 s
python ../Final_Benchmark/stress_harness.py --scripts skill/scripts --kind figure \
       --out tests --label ch03 --shared ../Shared_Skills   # 10/10 PASS
```

V3 状态：**已完成作品 / 已通过验收（本地）/ 未提交**。
