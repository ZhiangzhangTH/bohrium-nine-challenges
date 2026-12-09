# Challenge 07 V3 最终交付报告 — 学术 PPT 生成与编辑（ppt-6ad93034）

**状态：已完成作品 / 已通过验收（本地）/ 未提交**

- 交付目录：`bohrium/Bohrium_Final_Submission/Challenge_07/`
- 版本：V3（2026-12-09）
- 运行环境（本机实测）：Windows 10.0.26300 x64，Python 3.11.9，python-pptx 1.0.2，
  PyMuPDF 2.0（MuPDF 1.28.5），pypdf，Microsoft PowerPoint 16.0（COM 渲染）
- 官方隐藏案例：`case.json` 与 `output_contract` **未公开**；本报告所有数字来自自建夹具与 V2 回归夹具，
  **不代表官方 3 个固定案例的得分**。
- GitHub 链接：**未提供**。没有真实公开仓库，因此未创建 `GITHUB_URL.txt`，不编造链接（该项按 0 分计）。

---

## 0. 结论摘要

| 项 | 结果 | 证据 |
|---|---|---|
| Skill 包 | 14 个 UTF-8 文本文件，合计 **94,618 B**，最大 `SKILL.md` 21,329 B，0 symlink，0 图形产物 | `tests/test_v3_output.txt` 的 `package_audit` |
| 脚本一致性 | `skill/scripts/` 恰好 **10 个 `.py`**，与 `Shared_Skills/` **逐字节一致** | sha256 对比 + stress `drift` 项 |
| works 正向 | 3/3 `status=complete`，preflight 5/5，来源 7 条 0 问题 | `works/*/result.json` |
| works 负例 | 1/1 按设计 partial：伪造 `§7 Calibration` → verify rc=1，结构仍通过 | `works/gw150914_bad_source/source_check.json` |
| 真实渲染 | 4/4 案例均有 8 页 PDF（960×540 pt）+ 8 张 1600×900 PNG，字体 `MicrosoftYaHei` | `works/*/render_check.json`、PDF 字体表 |
| 自测 | **13/13 检查块 PASS；233 条断言 PASS、0 FAIL、7 INFO** | `tests/test_v3_output.txt` |
| 压力测试 | **9/9 PASS**（40 页长稿、跨领域、坏 JSON、缺文件、截断、多任务、drift） | `tests/stress_output.txt` |
| 单案例耗时 | 四步脚本 3.9–5.8 s；真实渲染 8.0–8.3 s；合计约 12–14 s（8 页 deck） | `works/build_report.json` |
| 未修复缺陷 | 不嵌图、不套模板、无自动 diff、`result.json.files/roles` 字段受限 | 本报告 §8 |

---

## 1. 任务与范围

题面要求：围绕「学术 PPT 生成与编辑」做一个可被 Agent 调用的 Skill，在固定案例上把论文材料
组织成**结构清楚、证据可追溯、可编辑、符合模板要求**的学术汇报产物，并保留页级来源与导出渲染检查。

V3 的取舍：

- 只做**从材料到页级叙事与可编辑 PPTX**这一条主线：页序规划、内容取舍、页级证据、演讲备注、版本编辑、导出复核。
- 不做论文精读/综述、不做数据可视化算法、不做写作润色、不做模板设计。
- 用**结构化中间表示 `slidespec.json`** 承接「角色—主张—要点—备注—来源」，下游（构建/校验/汇总/渲染）全部从它出发。
- 机械校验与科学判断分离：脚本只证明「文件在、文字可编辑、来源可锚定、结构完整」；科学正确性由逐页人工核对与案例级断言负责。

## 2. 目录与文件清单

```text
Challenge_07/
├── skill/                                  # 唯一需要上传的 Skill 包（纯文本，14 文件 / 94,618 B）
│   ├── SKILL.md                            # 入口：Workflow/Validation/Failure modes/Hard constraints/Budget/示例
│   ├── references/slide_grammar.md         # 页序、标题、要点、备注、来源、版本编辑规则
│   ├── references/platform_tools.md        # office-renderer/font-discovery/pdf-render-tool 的平台与本地实测
│   ├── tools/render_preview.ps1            # 本地真实渲染备用（PowerPoint COM；无则 rc=3）
│   └── scripts/                            # 10 个共享 .py（逐字节复制，不修改）
│       ├── verify_sources.py  build_pptx.py  validate_outputs.py  assemble_result.py
│       ├── fig_common.py      extract_pdf.py  inspect_template.py
│       └── render_abstract.py render_chart.py render_schematic.py
├── works/                                  # 本地证据（不进上传包）
│   ├── README.md  build_report.json
│   ├── gw150914/                           # 正向：引力波首次直接探测
│   ├── bnt162b2/                           # 正向：mRNA 疫苗 6 个月随访
│   ├── resnet/                             # 正向：残差学习
│   └── gw150914_bad_source/                # 负例：伪造来源
├── tests/
│   ├── run_tests.py                        # 13 个检查块
│   ├── build_works.py                      # 重建 works/
│   ├── test_v3_output.txt                  # 自测实测（233 PASS / 0 FAIL / 7 INFO）
│   ├── stress_output.txt  stress_ch07.json # 压力测试（9/9）
│   ├── fixtures/                           # V3 新夹具（7 个文件）
│   ├── v2_regression/                      # V2 夹具原样复制（7 个文件）
│   └── _work/                              # 运行产物（测试证据）
├── final_report.md
├── official_checklist.md
├── quality_assessment.md
└── changelog_v2_v3.md
```

`skill/` 内**没有任何** PPTX/PDF/PNG 正式产物；最小示例在 `SKILL.md` 内以「示例（synthetic）」标注。

## 3. Skill 设计（管线与不变量）

固定四步脚本链，任何一步非 0 即停：

```text
verify_sources.py  →  build_pptx.py  →  validate_outputs.py  →  assemble_result.py
   页级来源锚定         原生 pptx+证据       机械 preflight          result.json
```

之后（平台侧）用 `office-renderer` 渲染真实 PDF/PNG；本地用 `tools/render_preview.ps1`（PowerPoint COM）。

关键不变量：

1. `role ∈ {问题, 方法, 结果, 限制, 结论}`，标题必须以 `role｜` 开头；结果页与限制页不得省略。
2. 每页 3–5 条、单条 ≤ 42 汉字；备注 60–160 字，与正文分离。
3. 每个 slide 的 `source` 逐字等于 `source_material.txt` 的 SOURCE INDEX 某行。
4. 每个数字 token 必须在材料中逐字出现（PPTX 专用回查命令 + `tests` 的 `numbers_in_material`）。
5. `result.json` 的 `status` 由真实 `preflight.json` 与 `source_check.json` 决定，禁止手写。
6. 渲染结论以 `render_check.json` 为准；`evidence.json.renderer_available` 只是构建器能力标志（恒 false）。

## 4. works 实测（3 正向 + 1 负例）

三个正向案例的主题与 V2 的 Transformer 夹具不同：

| 案例 | 类型 | 页数 | status | preflight | 来源锚定 | 渲染 |
|---|---|---|---|---|---|---|
| `gw150914` | 引力波：双黑洞并合首次直接探测（PRL 2016） | 8 | complete | 5/5 | 7 条 0 问题 | PDF 8 页 / PNG 8 张 |
| `bnt162b2` | mRNA 疫苗 6 个月效力与安全性（NEJM 2021） | 8 | complete | 5/5 | 7 条 0 问题 | PDF 8 页 / PNG 8 张 |
| `resnet` | 残差学习与 152 层网络（CVPR 2016） | 8 | complete | 5/5 | 7 条 0 问题 | PDF 8 页 / PNG 8 张 |
| `gw150914_bad_source` | 负例：伪造 `§7 Calibration` | 8 | **partial** | 5/5 | **1 条失败** | PDF 8 页 / PNG 8 张 |

每案例 19 个文件（含 `preview/` 8 张 PNG），体积 509–542 KB：

| 案例 | pptx | PDF | PNG 合计 | 目录合计 |
|---|---|---|---|---|
| gw150914 | 49,121 B | 317,991 B | 155,967 B | 540,787 B |
| bnt162b2 | 48,930 B | 293,016 B | 150,188 B | 508,991 B |
| resnet | 48,811 B | 304,868 B | 156,507 B | 528,352 B |
| gw150914_bad_source | 49,121 B | 317,991 B | 155,967 B | 541,760 B |

要点：

- 每个案例的 6 个必需文件（`presentation.pptx`、`evidence.json`、`slides_text.txt`、`preflight.json`、
  `source_check.json`、`result.json`）齐全且非空，另有 `presentation.pdf`、8 张 PNG、`render_check.json`。
- 页序统一为 问题 → 方法 → 方法 → 结果 → 结果 → 限制 → 结论（封面单独 1 页）。
- 数字全部来自公开论文摘要/正文（GW150914 摘要、NEJM 结构化摘要、ResNet 摘要与 §1/§3/§4），
  逐 token 回查材料为 0 个未锚定项。
- 负例：`verify_sources` rc=1 并记录 `source not found in material`；build/validate 仍 rc=0；
  `assemble_result` 输出 `status=partial` 且带 `limits`。没有删文件或写假 JSON 来制造失败。

## 5. tests 实测（13 个检查块）

命令：`python tests/run_tests.py` → `tests/test_v3_output.txt`
结果：**13/13 检查块 PASS；233 条断言 PASS、0 FAIL、7 INFO**，耗时 66.5 s。

| # | 检查块 | 覆盖内容 | 结果 |
|---|---|---|---|
| 1 | environment | python-pptx / PyMuPDF / PowerPoint COM 探测 | PASS（3） |
| 2 | package_audit | 14 文件 / 94,618 B / 21,329 B 最大 / 无 symlink / 全 UTF-8 / 无图形 / 10 个 .py 逐字节一致 / SKILL.md 五节 + frontmatter | PASS（20） |
| 3 | v2_regression | V2 的 4 个正向夹具完整管线 + `case_bad`（rc=2）+ `case_bad_source`（rc=1 → partial） | PASS（36） |
| 4 | v3_fixture | V3 最小夹具完整管线、页数、output_contract | PASS（5） |
| 5 | error_format | 非法 JSON：verify/build/validate/assemble **全部 rc=2**、无 traceback、有错误说明、不产出 pptx | PASS（13） |
| 6 | incomplete | 空 `slides`：build **rc=2**、`slides is empty`、不产出 pptx；validate rc=1 | PASS（5） |
| 7 | corrupted_artifact | 截断 pptx 到 60%：validate **rc=1**、`all_pass=false`、失败项为 `pptx opens and contains slide text`、assemble partial | PASS（7） |
| 8 | multi_task | 3 个顺序任务 + 3 个并发 build：case_id 不串、前述产物哈希不变 | PASS（8） |
| 9 | version_edit | 只改第 2 页：新内容生效、旧内容不残留、未改页一致、同 spec 重建确定性 | PASS（9） |
| 10 | notes_separation | 备注写入 pptx notes、不进入 `slides_text.txt`、不等于 bullets 拼接 | PASS（10） |
| 11 | works_audit | 3 正向 + 1 负例：6 个必需文件、status、preflight、来源、数字逐 token、bullets 渲染 | PASS（65） |
| 12 | role_structure | 角色合法、标题前缀、3–5 条、≤42 字、备注 40–200 字、页序 | PASS（36） |
| 13 | render_preview | 新渲染 3 页夹具 + works PDF 页数/PNG 数量/1600×900/中文字体 | PASS（18） |

INFO（7 条）是如实披露的共享脚本限制，不是失败：

- `evidence.json.renderer_available=false`（构建器不渲染）；
- `result.json.files` 只列 4 个白名单文件（不含 `slides_text.txt`/`presentation.pdf`）；
- `result.json.roles` 对 pptx 为空（panels 管线遗留字段）。

## 6. 压力测试（官方 `Final_Benchmark/stress_harness.py`）

命令（与任务书一致）：

```powershell
python ...\Final_Benchmark\stress_harness.py --scripts ...\Challenge_07\skill\scripts `
  --kind pptx --out ...\Challenge_07\tests --label ch07 --shared ...\Shared_Skills
```

结果：**9/9 PASS**（`tests/stress_output.txt`，机器可读 `tests/stress_ch07.json`）：

| 套件 | 结果 | 实测 |
|---|---|---|
| basic pptx_standard | PASS | rc=0，1.65 s |
| basic pptx_long（40 页） | PASS | rc=0，1.93 s |
| basic pptx_crossdomain | PASS | rc=0，2.21 s（电催化 CO2 跨领域标题） |
| basic pptx_incomplete | PASS | 空 slides → rc=2 |
| malformed | PASS | 非法 JSON → rc=2，无 traceback |
| incomplete missing_file | PASS | 缺文件 → rc=2 |
| corrupted | PASS | 截断 pptx → validate rc=1、all_pass=false |
| multi | PASS | 3 次顺序运行，evidence case_id 各自归属 |
| drift vs_shared | PASS | 10 个 .py **identical** |

## 7. 包体与耗时实测

包体（官方限制：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink）：

| 指标 | 实测 | 限制 | 占比 |
|---|---|---|---|
| 文件数 | 14 | 50 | 28% |
| 合计 | 94,618 B（92.4 KB） | 2,097,152 B | 4.5% |
| 最大单文件 | 21,329 B（`SKILL.md`） | 512,000 B | 4.2% |
| symlink / 非 UTF-8 / 图形产物 | 0 / 0 / 0 | 0 | — |

耗时（本机冷启动逐进程，8 页 deck）：

| 案例 | verify | build | validate | assemble | 四步合计 | render |
|---|---|---|---|---|---|---|
| gw150914 | 0.24 | 2.65 | 2.69 | 0.21 | 5.79 s | 8.32 s |
| bnt162b2 | 0.22 | 1.86 | 1.87 | 0.22 | 4.17 s | 7.97 s |
| resnet | 0.18 | 1.84 | 1.69 | 0.20 | 3.91 s | 8.20 s |
| bad_source | 0.23 | 3.49 | 1.92 | 0.21 | 5.85 s | 8.19 s |

官方执行预算为 64 requests / 900 秒；本 Skill 的机械部分单案例约 12–14 秒（含渲染），
主要成本在模型抽取与核对，不在脚本。

## 8. 已知限制与未完成项（如实披露）

1. **不自动嵌入论文图表。** 共享构建器只渲染文本要点；需要图的页写「见图 N」定位。
   **没有**占位图、假曲线或凭空生成的图表。要放原图只能在 PowerPoint 中手工插入并保留图注。
2. **不自动套用组织方模板。** `build_pptx.py` 使用 python-pptx 默认母版的空白版式（13.333×7.5 in，16:9）；
   `inspect_template.py` 只能诊断模板结构。官方 concrete task 提到 actual master/layout-based template，
   **当前版本不承诺模板一致性**，这是 V3 最大的功能缺口。
3. **数字门禁不在主脚本里。** `verify_sources.py` 只对 `panels[].points` 做数字锚定（共享实现），
   PPTX 的数字在 `slides[].bullets`；本作品用 Workflow 命令 + `tests` 的 `numbers_in_material` 补偿，
   平台运行时若跳过该命令，数字只剩人工核对。
4. **`result.json` 字段受限。** `files` 只列 4 个白名单文件；`roles`/`layout`/`truncated_panels` 是
   panels 管线遗留，对 pptx 为空。角色实际写在 spec 与页标题前缀中（`evidence.title` 可查）。
5. **无自动逐页 diff。** 版本对比靠「保留 v1 spec + 只改目标页 + 重跑断言」；pptx 可用 PowerPoint 比较功能人工复核。
6. **无页脚/页码。** 构建器不写页码与页脚；需要时在模板或后处理中添加。
7. **字体依赖渲染端。** pptx 不嵌入字体；本机 PDF 实测 `MicrosoftYaHei` 子集 + Calibri，换机器可能替换。
8. **官方隐藏案例未公开，未在官方 3 个固定案例上运行**，无法给出官方得分或对照白板结论。
9. **未提交、无 GitHub 链接。** 未创建 `GITHUB_URL.txt`，不编造 URL；GitHub 附加分按 0 计。
10. **官方工具本地缺失。** `office-renderer` / `font-discovery` / `pdf-render-tool` 命令在本机均不存在；
    本机用 PowerPoint COM 做真实渲染（如实记为 `Microsoft PowerPoint COM (16.0)`），
    字体用 `matplotlib.font_manager` 枚举，PDF 用 PyMuPDF/pypdf 核对。

## 9. 复现步骤

```powershell
# 1) 重建 works/（真实调用 4 个脚本 + 真实渲染）
python tests/build_works.py

# 2) 自测（13 个检查块）
python tests/run_tests.py

# 3) 压力测试
python ..\Final_Benchmark\stress_harness.py --scripts skill\scripts --kind pptx `
  --out tests --label ch07 --shared ..\Shared_Skills
```

依赖：Python 3.11+、python-pptx、PyMuPDF、pypdf、Pillow；渲染需 Microsoft PowerPoint（COM）
或平台 `office-renderer`。

## 10. 诚实声明

- 本报告与 `quality_assessment.md` 的数字均来自本机真实运行（日志已落盘），没有估算或编造。
- 未使用官方隐藏案例的答案；works/tests 的材料是公开论文的压缩摘录或自建合成夹具，已在文件中注明。
- 没有声称「超过基础 Agent」——本地没有可比的 base-agent 运行记录，无法给出公平对照结论。
- 没有把 PowerPoint COM 冒充为官方 `office-renderer`；`render_check.json` 如实记录渲染器名称。
