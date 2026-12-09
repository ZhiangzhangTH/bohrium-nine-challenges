# 官方要求核对表 — Challenge 04 V3（challenge-9034312d）

> 依据：`official_tasks/CH04_challenge-9034312d/task.md`（题面 + Harbor 技术提交约定）、
> `official_tasks/CH04_challenge-9034312d/challenge.json`（resources / scoring）、
> `Official_Checklist/platform_rules.md`（平台规则汇总）。
> 核对时间：2026-12-09。状态只写「满足 / 部分满足 / 未完成 / 未适用」，不写推测性结论。

## 一、提交材料（题面 §3 表格）

| # | 官方要求 | 本作品对应物 | 状态 | 证据 |
|---|---|---|---|---|
| 1 | Skill 本体：`SKILL.md` + 实际使用的提示/规则/流程；写清用途、适用条件、调用方式、输入输出、异常处理 | `skill/SKILL.md`（frontmatter `name`/`description` 有效；`## Workflow` / `## Validation` / `## Failure modes` / `## Hard constraints` / `## Budget` 齐全） | 满足 | `skill/SKILL.md` |
| 2 | 运行必需的脚本与资源：版本、安装方式、路径、来源、使用条件 | `skill/scripts/` 共 8 个 `.py`：6 个共享模块（与 `Shared_Skills` 逐字节一致）+ `run_pipeline.py`（单入口）+ `write_matplotlibrc.py`（字体 rc 生成）；2 个 references；依赖 Python 3.11 / matplotlib / networkx / pypdf | 满足 | `tests/test_v3_output.txt` 的 `package_audit` 与 `pipeline_smoke` |
| 3 | 使用与方法说明：完整调用步骤、输入输出解释、关键方法、适用场景、限制、失败处理、自查方法 | `SKILL.md`（Workflow/Validation/Failure modes/已知限制）+ `references/relationship_grammar.md` + `references/export_and_fonts.md` | 满足 | 同上 |
| 4 | 最小调用示例：至少一组输入、调用方式和示意输出；**示意输出须标明为示例** | `SKILL.md` 的「最小调用示例（示例（synthetic））」：3 实体合成 spec + 4 条命令 + 示意输出 | 满足 | `skill/SKILL.md` 该节 |
| 5 | 不得用预制答案代替实际运行 | works 由 `tests/build_works.py` 真实调用脚本生成；`result.json` 由 `assemble_result.py` 生成 | 满足 | `works/build_report.json`、各 `result.json` |

## 二、输出要求（题面 §3「Skill 运行后的输出要求」）

| # | 要求 | 本作品 | 状态 | 证据 |
|---|---|---|---|---|
| 6 | 可编辑源文件：分层源文件，实体/关系/图例/数据映射正确 | `figure.svg`，文字为 `<text>`、无 `<image>` 位图；实体/关系/图例来自 spec | 满足 | 每个 works 案例的 `figure.svg`；`run_tests.py` 的「SVG 可编辑/<image>=0」断言 |
| 7 | 导出件：目标格式、尺寸、分辨率、字体、色彩检查 | `figure.pdf`（单页、页面=画布 pt、Type3 字体嵌入）+ `figure.png`（画布×DPI、pHYs=300、IEND 完整） | 满足 | `preflight.json` 10 项；`run_tests.py` 的 PDF/PNG 断言；PyMuPDF 字体名 `MicrosoftYaHei` |
| 8 | 来源与修改记录：元素来源、版本、数据映射、人工确认；关键图面可核验，异常有说明 | `provenance.json`（每个实体/关系的 source + `spec_sha256` + 生成时间）、`source_check.json`、`failure.json`（负例） | 满足 | `works/*/provenance.json`、`source_check.json` |
| 9 | 结构化结果：输入标识、主结果、证据/来源定位、运行状态、不确定性 | `result.json`：`case_id`、`status`、`files`、`counts`、`verification`、`source_anchoring`、`output_contract`；partial 时带 `limits` | 满足 | `works/*/result.json` |
| 10 | 材料缺失、无法判断、运行失败要分别说明 | 缺失→`failure.json`+`limits`；无法判断（原文没写方向/空间）→不画并在 README 限制中说明；运行失败→退出码与 stderr 落盘 | 满足 | `works/membrane_bad_ref/failure.json`；各 README「限制」 |

## 三、Harbor 运行约定（task.md「Harbor技术提交约定」）

| # | 约定 | 本作品 | 状态 | 说明 |
|---|---|---|---|---|
| 11 | 创建 `/app/submission/SKILL.md`，frontmatter `name`/`description` 有效 | 交付树为 `Challenge_04/skill/SKILL.md`；上传时将该目录内容作为 Skill 包 | 部分满足 | 目录名按本次交付约定为 `skill/`，平台要求的是包内根级 `SKILL.md`；未实际执行上传，无法验证平台侧路径映射 |
| 12 | 输入 `/input/case.json` 与 `task.md`；工作 `/app/work`；产物 `/app/output` | 脚本只接受命令行参数（spec / material / outdir），不依赖当前目录或个人绝对路径 | 满足（设计） | 未在平台容器内实跑；本地用相对/绝对路径均通过 |
| 13 | `result.json` 必须含原 `output_contract` 全部字段与 `case_id` | `assemble_result.py` 透传 `spec.output_contract` 并写 `case_id`；works 的 spec 内含 `output_contract` 示例 | 部分满足 | 官方 `output_contract` 字段名**未公开**，无法逐字段对齐；当前覆盖题面表格要求的字段 |
| 14 | 可编辑 Office/图示输出应有真实渲染 PDF/PNG 预览 | 每个正向案例都有真实 `figure.pdf` + `figure.png` | 满足 | `works/*/figure.pdf|png` |
| 15 | 部分结果必须说明限制 | `status=partial` 时 `limits` 字段；负例 README + `failure.json` | 满足 | `works/membrane_bad_ref/result.json` |
| 16 | 不得伪造缺失软件状态或科学数据 | 官方 `font-discovery`/`office-renderer` 本地缺失已如实标注；负例不产出 figure；无编造数值 | 满足 | `references/export_and_fonts.md`、§六 |
| 17 | 预算：64 model requests / 900 秒 / 16384 token | 机械管线单案例 5–7 秒（实测 7.07 秒 / 8 实体） | 满足（脚本侧） | 模型调用次数由平台记录，本作品不伪造 |
| 18 | Skill 资源：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink | 11 文件 / 77,419 B / 最大 21,667 B / 0 symlink / 0 非 UTF-8 / 0 图形产物 | 满足 | `tests/test_v3_output.txt` 的 `package_audit` |
| 19 | 不提交预制答案或正式测试输出 | `skill/` 内无 PNG/PDF/SVG；示例标注「示例（synthetic）」；works/tests 只在本地证据目录 | 满足 | `skill/` 文件清单 |

## 四、官方 resources 与本地可用性

| 资源 | 官方是否列出 | 本机是否存在 | 处置 |
|---|---|---|---|
| `official-deepseek-harness` | 是 | 否（平台运行时） | 未使用；不伪造运行记录 |
| `scientific-python` | 是 | 是（Python 3.11.9 / matplotlib 3.8.2 / networkx 3.4.2） | 使用 |
| `pdf-text-tool` | 是 | 否 | 用 pypdf 读页数/页面尺寸/结构 |
| `pdf-render-tool` | 是 | 否 | 用 PyMuPDF 渲染 PDF→PNG 做目视核对 |
| `ocr-tool` | 是 | 否 | 不适用（输入是文本材料） |
| `latex-compiler` | 是 | 否 | 不适用 |
| **`office-renderer`** | 是 | **否**（`Get-Command soffice`/`libreoffice` 无结果） | 本题图为 SVG/PDF/PNG，不依赖；PPTX 预览留给平台侧 |
| `browser-automation` | 是 | 否 | 不适用 |
| **`font-discovery`** | 是 | **否**（`Get-Command font-discovery` 无结果） | 用 `matplotlib.font_manager` 枚举 + `config/matplotlibrc` 固定回退链 |
| `interface-example` / `execution-contract` / `scientific-tools-provenance` | 是（document/data） | 未见随题下发 | 未引用；不推测其内容 |

## 五、评分维度 → 可核验证据（不写自评分）

| 维度（题面） | 本作品的可核验证据 | 未覆盖/风险 |
|---|---|---|
| 实际效果 40（完成度/正确性/完整性/可核验性） | 3 个正向案例 `complete` + 10/10 preflight；方向金标准边集；步骤编号对照；provenance 逐元素来源 | 未在官方隐藏案例运行；布局为流向图非物理装配图 |
| 使用增益 25（质量/效率/可验证） | 管线确定性、单案例 5–7 秒、失败路径有明确退出码；可复跑 | **没有 base-agent 对照记录**，无法证明「增益」；不声称超过基线 |
| 创新增益 15（新能力/方法/证据） | 「实体—连接—步骤—流向」IR + 来源连续子串锚定 + 机械 preflight 决定 status + 方向词序校验 | 方法为工程组合，非全新算法；证据限于自建夹具 |
| 可靠体验 10（调用/稳定/异常） | 坏 JSON→2、未知实体→2、锚定失败→1、截断 PDF→1、多任务无串扰、40 实体压力通过 | 有环布局裁剪未修复；空间关系不编码 |
| 生态贡献 10（文档/复用/分享） | SKILL.md 五节齐全、2 份 references、6 个 V3 夹具 + 6 个 V2 回归夹具、run_tests/build_works 可复跑、包体远低于限制 | 无公开仓库/GitHub 链接；未做社区分享 |
| GitHub 附加 5 | — | **未提供**：无真实公开链接，未创建 `GITHUB_URL.txt`，按 0 分计 |

## 六、自动核验命令（可复跑）

```powershell
python tests/build_works.py        # 重建 4 个 works 案例（3 正向 + 1 负例）
python tests/run_tests.py          # 15 个检查块；期望 15/15 PASS、0 FAIL、2 INFO
python ..\Final_Benchmark\stress_harness.py --scripts skill\scripts --kind figure `
  --out tests --label ch04 --shared ..\Shared_Skills    # 期望 10/10 PASS
```

期望输出摘要：

- `tests/test_v3_output.txt`：`案例/检查块：15/15 PASS；已知缺陷（INFO）：3 项`、`总体结论：PASS`
- `tests/stress_output.txt`：`SUMMARY ch04 (figure): 10/10`

## 七、未完成/无法确认事项（明确列出）

1. **未提交**：没有 `playground submit` 轨迹，本会话不生成也不伪造轨迹。
2. **无 GitHub 链接**：不编造 `GITHUB_URL.txt`。
3. **官方隐藏案例未公开**：`case.json` / `output_contract` 字段名未知，无法验证平台侧逐字段对齐。
4. **平台容器内未实跑**：本地 Windows 环境通过；`/app/work`、`/app/output` 路径映射未验证。
5. **有环布局裁剪未修复**：见 `final_report.md` §8 的实测数据。
