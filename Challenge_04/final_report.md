# Challenge 04 V3 最终交付报告 — 实验装置与技术路线图（challenge-9034312d）

**状态：已完成作品 / 已通过验收（本地）/ 未提交**

- 交付目录：`bohrium/Bohrium_Final_Submission/Challenge_04/`
- 版本：V3（2026-12-09）
- 运行环境（本机实测）：Windows 10.0.26300 x64，Python 3.11.9，matplotlib 3.8.2，networkx 3.4.2，pypdf 6.21.4，PyMuPDF 2.0
- 官方隐藏案例：`case.json` 与 `output_contract` **未公开**；本报告的所有数字均来自自建夹具与 V2 回归夹具，**不代表官方 3 个固定案例的得分**。
- GitHub 链接：**未提供**。没有真实公开仓库，因此未创建 `GITHUB_URL.txt`，不编造链接（该项按 0 分计）。

---

## 0. 结论摘要

| 项 | 结果 | 证据 |
|---|---|---|
| Skill 包 | 14 个 UTF-8 文本文件，合计 84,189 B（82.2 KB），最大 18,171 B，0 symlink | `tests/test_v3_output.txt` 的 `package_audit` 块 |
| 脚本一致性 | `skill/scripts/` 共 8 个 `.py`：6 个共享模块与 `Shared_Skills/` **逐字节一致**，另含本题专用 `run_pipeline.py`、`write_matplotlibrc.py` | sha256 对比 + `package_audit` 的脚本集合断言 |
| works 正向案例 | 3/3 `status=complete`，preflight 10/10，来源锚定 0 问题 | `works/*/result.json`、`preflight.json`、`source_check.json` |
| works 负例 | 2/2 按设计失败：①render 阶段拦截（rc=2，status=partial，未伪造 figure）；②PDF 截断（7 文件齐全但 preflight 拦截 `%%EOF`，status=partial） | `works/membrane_bad_ref/failure.json`、`works/filtration_truncated/preflight.json` |
| 自测 | 15/15 个检查块 PASS；215 条 PASS、0 FAIL、3 条 INFO（已知缺陷） | `tests/test_v3_output.txt` |
| 压力测试 | 10/10 PASS（长输入 40 实体、跨领域、坏 JSON、缺文件、截断产物、多任务、drift、共享常量注入） | `tests/stress_output.txt`、`tests/stress_ch04.json` |
| 单案例耗时 | 约 5–7 秒（8 实体案例实测 7.07 秒，含 4 次 Python 启动） | 本报告 §7 |
| 未修复缺陷 | ①有环 spring 布局节点框越界（最大 0.375 in，底部节点与图例重叠）；②分层布局节点框重叠（V2 `case_step_number` 实测 0.61 in / 0.255 in²） | 本报告 §8、`tests/test_v3_output.txt` INFO 行 |

---

## 1. 任务与范围

题面要求：围绕「实验装置与技术路线图」做一个可被 Agent 调用的 Skill，在固定案例上把材料变成
**可编辑源文件 + 目标导出件 + 来源与修改记录**，并保证实体、连接、步骤、流向可复核。

本 V3 的取舍：

- 只做**结构图**（装置连接、工艺流程、技术路线），不做数据拟合、不判断实验方案科学性、不做期刊排版。
- 用**结构化中间表示（spec.json）**承接「实体—连接—步骤—流向」，所有下游（渲染/校验/结果）都从它出发。
- 机械校验与语义判断分离：脚本只证明「文件在、文字可编辑、来源可锚定、结构完整」，方向与科学正确性由案例级断言 + 人工核对负责。

## 2. 目录与文件清单

```text
Challenge_04/
├── skill/                              # 唯一需要上传的 Skill 包（纯文本）
│   ├── SKILL.md                        # 入口：用途/Workflow/Validation/Failure modes/Hard constraints/Budget/示例
│   ├── config/matplotlibrc             # 中文字体回退链
│   ├── references/
│   │   ├── relationship_grammar.md     # 实体/关系/方向/分流合流回流规则
│   │   └── export_and_fonts.md         # 导出参数、字体、官方工具本地实测
│   └── scripts/                        # 8 个 .py：6 个共享模块（逐字节复制）+ run_pipeline / write_matplotlibrc
│       ├── verify_sources.py  render_schematic.py  validate_outputs.py  assemble_result.py
│       ├── fig_common.py      build_pptx.py        extract_pdf.py       inspect_template.py
│       └── render_abstract.py render_chart.py
├── works/                              # 本地证据（不进上传包）
│   ├── README.md  build_report.json
│   ├── membrane_apparatus/             # 正向：膜分离装置
│   ├── photocatalysis_apparatus/       # 正向：光催化反应装置
│   ├── photocatalysis_route/           # 正向：光催化薄膜技术路线
│   ├── membrane_bad_ref/               # 负例：关系引用缺失部件（render 拦截）
│   └── filtration_truncated/           # 负例：产物齐全但 PDF 被截断（preflight 拦截）
├── tests/
│   ├── run_tests.py                    # 15 个检查块的自测入口
│   ├── build_works.py                  # 用 skill/scripts 重建 works/
│   ├── README.md                       # 夹具清单与已知 INFO 说明
│   ├── test_v3_output.txt              # 自测实测报告（215 PASS / 0 FAIL / 2 INFO）
│   ├── stress_output.txt               # 压力测试 stdout（10/10）
│   ├── stress_ch04.json                # 压力测试机器可读结果
│   ├── cases/                          # V3 新夹具（6 个）
│   ├── v2_regression/                  # V2 的 6 个夹具原样复制（回归）
│   └── _work/                          # 运行产物（测试证据，含 PDF 预览 PNG）
├── final_report.md
├── official_checklist.md
├── quality_assessment.md
└── changelog_v2_v3.md
```

`skill/` 内**没有任何** PNG/PDF/SVG 正式产物；最小示例在 `SKILL.md` 内以「示例（synthetic）」明确标注。

## 3. Skill 设计（管线与不变量）

固定四步，任何一步非 0 即停（见 `skill/SKILL.md` 的 `## Workflow`）：

```text
verify_sources.py  →  render_schematic.py  →  validate_outputs.py  →  assemble_result.py
   来源锚定               SVG/PNG/PDF             机械 preflight           result.json
```

关键不变量：

1. `kind ∈ {component, step, milestone}`，`type ∈ {flows_to, leads_to}`，`label` 用原文拼写。
2. 每个实体/关系的 `source` 必须是 `source_material.txt` 的连续子串（去空白后）。
3. 方向：`from` 上游、`to` 下游；「回流/返回」才允许出现反向词序。
4. `result.json` 的 `status` 由真实 `preflight.json` 决定，禁止手写。
5. 机械校验（10 项）：四件套存在、SVG 可编辑文本、PNG DPI、PNG 结构（IEND）、PDF 结构（%%EOF）、provenance 覆盖、无 UNSPECIFIED 来源。

## 4. works 实测（3 正向 + 2 负例）

三个正向案例都换成了与 V2（油浴回流 / 水热粉体）不同的新夹具：

| 案例 | 类型 | 实体/关系 | status | preflight | 来源锚定 | 主要产物 |
|---|---|---|---|---|---|---|
| `membrane_apparatus` | 膜分离评价装置：原料液罐→蠕动泵→超滤膜组件→渗透液/浓缩液双出口 | 5/4 | complete | 10/10 | 9 条 0 问题 | SVG 8,351 B；PNG 114,432 B；PDF 30,530 B |
| `photocatalysis_apparatus` | 光催化反应装置：氙灯照射、冷却水夹套、取样进气相色谱 | 5/3 | complete | 10/10 | 8 条 0 问题 | SVG 7,583 B；PNG 113,799 B；PDF 29,975 B |
| `photocatalysis_route` | 光催化薄膜技术路线：①–⑥ 六步 + M1/M2 里程碑 | 8/7 | complete | 10/10 | 15 条 0 问题 | SVG 11,788 B；PNG 174,181 B；PDF 47,007 B |
| `membrane_bad_ref` | 负例①：漏抽「压力表」实体，relationship 仍指向 `gauge` | 3/2 | partial | all_pass=false | 通过（问题不是来源） | `failure.json` + 真实 preflight；**无 figure** |
| `filtration_truncated` | 负例②：减压过滤装置，生成后故意把 PDF 截到 60% | 4/3 | partial | all_pass=false（`%%EOF` 缺失） | 通过 | 7 个文件齐全，`figure.pdf` 16,515 B（截断后） |

细节：

- 正向案例目录均含 `figure.svg / figure.png / figure.pdf / provenance.json / preflight.json / source_check.json / result.json`（另附 `spec.json`、`source_material.txt`、`README.md`），共 10 个文件。
- `result.json.files` 列出 6 类产物（result.json 自身由脚本落盘，不计入 files 列表）。
- `provenance.spec_sha256` 与 spec 重算值逐一相等（`run_tests.py` 独立校验）。
- 负例①`membrane_bad_ref`：`verify_sources` 通过（证明不是伪造来源），`render_schematic` 退出码 2 并打印
  `relationship references unknown entity id: 'gauge'`；随后在空目录上真实运行 `validate_outputs` 得到 `all_pass=false`，
  `assemble_result` 生成 `status=partial` 的 `result.json`。**没有** PNG/PDF/SVG/provenance——不伪造。
- 负例②`filtration_truncated`：先正常生成 7 个文件（status=complete），再把 `figure.pdf` 截到 60%（保留 `%PDF`、丢 `%%EOF`），
  重跑 `validate_outputs` 得 rc=1、`preflight.all_pass=false`，`assemble_result` 输出 `status=partial`。
  该目录 7 个文件齐全，用于证明「产物损坏不会被静默放过」。

图示（PNG 预览）：`works/membrane_apparatus/figure.png`、`works/photocatalysis_apparatus/figure.png`、
`works/photocatalysis_route/figure.png`；PDF 已用 PyMuPDF 栅格化核对，字体为 `MicrosoftYaHei` 子集，中文无方框。

## 5. tests 实测（覆盖率与结果）

命令：`python tests/run_tests.py` → `tests/test_v3_output.txt`
结果：**15/15 检查块 PASS；215 条断言 PASS、0 FAIL、3 条 INFO（已知缺陷）**。

| 覆盖项 | 夹具 | 断言要点 | 结果 |
|---|---|---|---|
| V2 回归（正向 4） | `tests/v2_regression/case_apparatus|case_route|case_flow_branch|case_step_number` | 同一套 V2 夹具在 V3 脚本下完整管线通过、计数一致、金标准边集一致 | PASS |
| V2 回归（负向 2） | `case_bad` / `case_bad_source` | unknown entity id → rc=2；source not found → rc=1 | PASS |
| V3 新夹具（正向 3） | `gas_manifold` / `step_number_v3` / `membrane_recycle` | 完整管线 + 方向 + 编号 + 环布局 | PASS |
| 错误格式 | `cases/bad_json.json` | verify/render/assemble 均 **rc=2**、无 traceback | PASS |
| 不完整 | `cases/bad_ref.json` | 关系引用缺失部件：verify 通过、render **rc=2**、不产出半成品 SVG | PASS |
| 来源锚定失败 | `cases/bad_source.json` | verify **rc=1**、`source not found in material` | PASS |
| 损坏产物 | 真实 `gas_manifold/figure.pdf` 截断到 60%（保留 `%PDF`、丢 `%%EOF`） | validate **rc=1**、`all_pass=false`、失败项为 `PDF structurally complete (%%EOF)` | PASS |
| 多任务连续 | 同进程渲染 3 个任务 + 顺序 CLI A→B | 每个 provenance 的 case_id 正确；A 的产物字节哈希在 B 运行后不变 | PASS |
| 方向正确性 | 全部 7 个正向案例 | 金标准边集逐一相等 + 逐边「词序/回流词」校验 | PASS |
| 步骤编号对照 | `case_route`（①–④）、`case_step_number`（1.–5.）、`step_number_v3`（步骤1–4） | 编号连续 1..N、label 逐字可查、正文出现顺序递增、step_i→step_{i+1} 链条完整 | PASS |
| 包体审计 | `skill/` | 11 文件 / 77,419 B / 最大 21,667 B（SKILL.md）/ 无 symlink / 全 UTF-8 / 无图形产物 / 8 个 .py（6 个与共享一致） | PASS |

## 6. 压力测试（官方 `Final_Benchmark/stress_harness.py`）

命令（与任务书一致）：

```powershell
python ...\Final_Benchmark\stress_harness.py --scripts ...\Challenge_04\skill\scripts `
  --kind figure --out ...\Challenge_04\tests --label ch04 --shared ...\Shared_Skills
```

结果：**10/10 PASS**（`tests/stress_output.txt`，机器可读 `tests/stress_ch04.json`）：

| 套件 | 结果 | 说明 |
|---|---|---|
| basic figure_standard | PASS | rc=0，1.9 s，产出 svg/png/provenance |
| basic figure_long | PASS | 40 实体链，rc=0，2.0 s |
| basic figure_crossdomain | PASS | 8 个中文装置名，rc=0 |
| basic figure_incomplete | PASS | 缺 `entities` → rc=2 |
| malformed | PASS | 非法 JSON → rc=2，无 traceback |
| incomplete missing_file | PASS | 缺文件 → rc=2 |
| corrupted | PASS | 截断 SVG → validate rc=1、all_pass=false |
| multi | PASS | 3 次顺序运行，provenance 各自归属 |
| drift vs_shared | PASS | 6 个共享 .py **identical**；4 个同族脚本已按重构移除（图管线不调用） |
| sharedmod colour_patch | PASS | 改 `fig_common` 颜色常量后新颜色进入 SVG |

## 7. 包体与耗时实测

包体（官方限制：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink）：

| 指标 | 实测 | 限制 | 占比 |
|---|---|---|---|
| 文件数 | 14 | 50 | 28% |
| 合计 | 84,189 B（82.2 KB） | 2,097,152 B | 4.0% |
| 最大单文件 | 18,171 B（`SKILL.md`） | 512,000 B | 3.5% |
| symlink / 非 UTF-8 / 图形产物 | 0 / 0 / 0 | 0 | — |

耗时（本机，冷启动逐进程调用；`photocatalysis_route`，8 实体）：

| 阶段 | 耗时 |
|---|---|
| verify_sources | 0.99 s |
| render_schematic | 2.77 s |
| validate_outputs | 2.20 s |
| assemble_result | 1.11 s |
| **合计** | **7.07 s** |

官方执行预算为 64 requests / 900 秒；本 Skill 的机械部分单案例 5–7 秒，主要成本在模型抽取与核对，不在脚本。

## 8. 已知限制与未完成项（如实披露）

1. **有环布局裁剪——未修复。**
   含反馈环时共享渲染器改用 `networkx.spring_layout(seed=42)`，只保证节点**中心**在画布内，未给节点框预留边距。
   实测：
   - V2 回归 `case_flow_branch`（7.5×5.0 in）：3/5 个节点框越界，最大 **0.32 in**（tank / column / storage）。
   - V3 `membrane_recycle`（7.5×5.0 in）：3/5 个越界，最大 **0.375 in**（feed_tank / permeate / concentrate），
     且底部节点与图例重叠（见 `tests/_work/membrane_recycle/figure.png`）。
   V2 报告把它描述为「边界轻微裁剪」，**实测并非轻微**。V3 要求 `scripts/` 与 `Shared_Skills` 逐字节一致，
   因此未改脚本；works 的三个正向案例全部是 DAG（无环），未把裁剪图当作正式交付。
   规避建议：含环图导出 SVG 后手工挪动 2–3 个节点，或拆成「主流程 DAG + 回流支路注释」。
2. **分层布局的节点框重叠——未修复（V3 新测量）。**
   层间距 = `(画布宽 − 0.24) / 层数`，不随节点框宽度自适应；层数多或 label 长时相邻框互相压住。
   实测 V2 回归 `case_step_number`（8 in 宽、6 层）：间距 1.29 in、最大框宽 1.90 in，**重叠 0.61 in**、
   最大重叠面积 **0.255 in²**，共 5 对节点框重叠（PNG 中可见文字被边框压住）。
   V3 的 works 夹具通过「画布宽 ≈ 1.7 × 层数」规避（`photocatalysis_route` 6 层 / 10 in，重叠 0 对），
   但这是夹具设计规避，不是渲染器修复；真实长步骤输入仍会重叠。
3. **布局是流向图，不是物理装配图。** 原文「置于下方 / 固定于」这类空间关系不画箭头，也不保证上下方位与实物一致
   （`photocatalysis_apparatus` 的磁力搅拌器即无连线的孤立实体，provenance 保留其来源）。
4. **机械校验不判科学正确性。** `preflight` 通过 ≠ 图正确；方向与语义靠案例级断言与人工核对。
5. **PDF 文本不可靠抽取。** matplotlib Type3 字体子集使 `pypdf.extract_text()` 得到字形编码；中文正确性须目视 PDF 预览。
6. **官方隐藏案例未公开。** 未在官方 3 个固定案例上运行，无法给出官方得分或对照白板结论。
7. **未提交、无 GitHub 链接。** 未创建 `GITHUB_URL.txt`，不编造 URL；GitHub 附加分按 0 计。
8. **官方工具本地缺失。** `font-discovery` / `office-renderer` 在本机均不存在（`Get-Command` 无结果），
   Skill 用 matplotlib 字体枚举 + pypdf/PyMuPDF 替代；平台运行时若提供，按 `references/export_and_fonts.md` 的说明接入。

## 9. 复现步骤

```powershell
# 1) 重建 works/（真实调用 4 个脚本）
python tests/build_works.py

# 2) 自测（V2 回归 + V3 新夹具 + 异常 + 多任务 + 包体）
python tests/run_tests.py

# 3) 压力测试
python ..\Final_Benchmark\stress_harness.py --scripts skill\scripts --kind figure `
  --out tests --label ch04 --shared ..\Shared_Skills
```

依赖：Python 3.11+、matplotlib、networkx、pypdf（导出检查）、PyMuPDF（仅目视预览，可选）。

## 10. 诚实声明

- 本报告与 `quality_assessment.md` 中的数字均来自本机真实运行（日志已落盘），没有估算或编造。
- 未使用官方隐藏案例的答案；works 与 tests 的夹具均为自建合成材料，`spec.json` 中已注明。
- 没有声称「超过基础 Agent」——本地没有可比的 base-agent 运行记录，无法给出公平对照结论。
