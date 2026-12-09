# 官方要求核对表 — Challenge 07 V3（ppt-6ad93034）

> 依据：`official_tasks/CH07_ppt-6ad93034/task.md`（题面 + Harbor 技术提交约定）、
> `official_tasks/CH07_ppt-6ad93034/challenge.json`（resources / scoring）、
> `Official_Checklist/platform_rules.md`（平台规则汇总）。
> 核对时间：2026-12-09。状态只写「满足 / 部分满足 / 未完成 / 未适用」，不写推测性结论。

## 一、提交材料（题面 §3 表格）

| # | 官方要求 | 本作品对应物 | 状态 | 证据 |
|---|---|---|---|---|
| 1 | Skill 本体：`SKILL.md` + 实际使用的提示/规则/流程；写清用途、适用条件、调用方式、输入输出、异常处理 | `skill/SKILL.md`（frontmatter `name: academic-ppt` + `description`；`## Workflow` / `## Validation` / `## Failure modes` / `## Hard constraints` / `## Budget` 齐全） | 满足 | `skill/SKILL.md` |
| 2 | 运行必需的脚本与资源：版本、安装方式、路径、来源、使用条件 | `skill/scripts/` 10 个 `.py`（与 `Shared_Skills/` 逐字节一致）+ `tools/render_preview.ps1` + 2 份 references；依赖 Python 3.11 / python-pptx 1.0.2 / PyMuPDF / pypdf / PowerPoint COM | 满足 | `tests/test_v3_output.txt` 的 `package_audit`；`stress_output.txt` 的 `drift` |
| 3 | 使用与方法说明：完整调用步骤、输入输出解释、关键方法、适用场景、限制、失败处理、自查方法 | `SKILL.md`（Workflow/Validation/Failure modes/已知限制）+ `references/slide_grammar.md` + `references/platform_tools.md` | 满足 | 同上 |
| 4 | 最小调用示例：至少一组输入、调用方式和示意输出；**示意输出须标明为示例** | `SKILL.md` 的「最小调用示例（示例（synthetic））」：合成材料 + 3 页 spec + 5 条命令 + 示意输出 | 满足 | `skill/SKILL.md` 该节 |
| 5 | 不得用预制答案代替实际运行 | works 由 `tests/build_works.py` 真实调用脚本生成；`result.json` 由 `assemble_result.py` 生成 | 满足 | `works/build_report.json`、各 `result.json` |

## 二、输出要求（题面 §3「Skill 运行后的输出要求」）

| # | 要求 | 本作品 | 状态 | 证据 |
|---|---|---|---|---|
| 6 | 可编辑演示文件：页级结构、主张、图表、讲稿/备注和模板结果 | `presentation.pptx`：原生文本框（非截图）+ 演讲者备注；页级角色与主张在 `slidespec.json` / 标题前缀；**图表仅文字定位，不嵌图** | 部分满足 | `works/*/presentation.pptx`；限制见 `final_report.md` §8.1 |
| 7 | 页级证据映射：每页内容对应论文图、表、章节或数据；引用准确、未改写事实 | `evidence.json` 逐页 `title/source`；`source_check.json` 7 条 0 问题；数字逐 token 回查 | 满足（章节级） | `works/*/evidence.json`、`source_check.json` |
| 8 | 渲染与版本记录：源文件、导出件、字体/模板和修改记录；可打开、播放、编辑并复核 | `presentation.pdf` + `preview/*.png`（真实渲染）+ `render_check.json`；`slidespec.version` 透传；v1/v2 重跑断言 | 满足（无自动 diff） | `works/*/render_check.json`；`tests` 的 version_edit |
| 9 | 结构化结果：输入标识、主结果、证据/来源定位、运行状态和不确定性 | `result.json`：`case_id`、`status`、`files`、`counts`、`verification`、`source_anchoring`、`output_contract`；partial 时带 `limits` | 部分满足 | `result.json.files` 只列 4 个白名单文件；`roles` 为空（共享脚本对 pptx 不填） |
| 10 | 材料缺失、无法判断、运行失败要分别说明 | 缺失→`verify rc=1` + `problems`；无法判断→不写该 claim；运行失败→rc + `limits`；负例 `gw150914_bad_source` | 满足 | `works/gw150914_bad_source/source_check.json`、`result.json` |

## 三、Harbor 运行约定（task.md「Harbor技术提交约定」）

| # | 约定 | 本作品 | 状态 | 说明 |
|---|---|---|---|---|
| 11 | 创建 `/app/submission/SKILL.md`，frontmatter 有效 | 交付树为 `Challenge_07/skill/SKILL.md`；上传时将该目录内容作为 Skill 包 | 部分满足 | 目录名按本次交付约定为 `skill/`；未实际执行上传，无法验证平台侧路径映射 |
| 12 | 输入 `/input/case.json` 与 `task.md`；工作 `/app/work`；产物 `/app/output` | 脚本只接受命令行参数（spec / material / outdir），不依赖当前目录或个人绝对路径 | 满足（设计） | 未在平台容器内实跑 |
| 13 | `result.json` 必须含原 `output_contract` 全部字段与 `case_id` | `assemble_result.py` 透传 `spec.output_contract` 并写 `case_id`；works 的 spec 内含 `output_contract` 示例 | 部分满足 | 官方 `output_contract` 字段名**未公开**，无法逐字段对齐 |
| 14 | 可编辑 Office/slide 输出应有真实渲染 PDF/PNG 预览 | 每个案例真实导出 8 页 PDF（960×540 pt）+ 8 张 1600×900 PNG，字体 `MicrosoftYaHei` 子集 | 满足 | `works/*/presentation.pdf`、`preview/`、`render_check.json` |
| 15 | 部分结果必须说明限制 | `status=partial` 时 `limits` 字段；负例 README 说明 | 满足 | `works/gw150914_bad_source/result.json` |
| 16 | 不得伪造缺失软件状态或科学数据 | 官方 `office-renderer`/`font-discovery`/`pdf-render-tool` 本机不存在，已如实标注；渲染器如实记为 PowerPoint COM；数字逐条来自公开论文 | 满足 | `references/platform_tools.md`、§四 |
| 17 | 预算：64 model requests / 900 秒 / 16384 token | 四步脚本 3.9–5.8 s + 渲染 8.0–8.3 s / 8 页 deck | 满足（脚本侧） | 模型调用次数由平台记录，本作品不伪造 |
| 18 | Skill 资源：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink | 14 文件 / 94,618 B / 最大 21,329 B / 0 symlink / 0 非 UTF-8 / 0 图形产物 | 满足 | `tests/test_v3_output.txt` 的 `package_audit` |
| 19 | 不提交预制答案或正式测试输出；提交包只收文本类文件 | `skill/` 内无 PPTX/PDF/PNG，全部为文本（.md/.py/.ps1）；示例标注「示例（synthetic）」 | 满足 | `skill/` 文件清单；`package_audit` 的「无图形/Office 产物」项 |
| 20 | 二进制文档（pdf/docx/pptx）不得进入提交包 | 上传包应**只打包 `skill/`**（14 个文本文件）；`works/` 的 pptx/pdf/png 是本地证据，**不随包上传** | 满足（交付结构） | `works/README.md` 首行、`final_report.md` §2 |
| 21 | 官方 concrete task：actual master/layout-based editable template、fixed audience/time/slide count | 支持 `audience`/`duration_min`/`n_slides` 字段；**不自动套用模板**（默认空白版式） | 部分满足 | 见 `final_report.md` §8.2；这是最大缺口 |

## 四、官方 resources 与本地可用性

| 资源 | 官方是否列出 | 本机是否存在 | 处置 |
|---|---|---|---|
| `official-deepseek-harness` | 是 | 否（平台运行时） | 未使用；不伪造运行记录 |
| `scientific-python` | 是 | 是（Python 3.11.9 / python-pptx 1.0.2） | 使用 |
| `pdf-text-tool` | 是 | 否 | 用 PyMuPDF（`extract_pdf.py`）抽页级文本 |
| `pdf-render-tool` | 是 | 否 | 用 PyMuPDF 核对 PDF 页数/字体 |
| `ocr-tool` | 是 | 否 | 不适用（输入为文本/可选 PDF 文本层） |
| `latex-compiler` | 是 | 否 | 不适用（公式以文本给出） |
| **`office-renderer`** | 是 | **否**（命令不存在，`soffice` 也没有）；但 PowerPoint COM 16.0 可用 | 平台优先调用；本地用 `tools/render_preview.ps1` 真实导出；都没有时 `renderer_available=false` |
| `browser-automation` | 是 | 否 | 不适用 |
| **`font-discovery`** | 是 | **否**（命令不存在）；`Microsoft YaHei`/`SimHei`/`Noto Sans SC` 可用 | 不硬编码字体；渲染后记录实际字体 |
| `interface-example` / `execution-contract` / `scientific-tools-provenance` | 是（document/data） | 未见随题下发 | 未引用；不推测其内容 |

## 五、评分维度 → 可核验证据（不写自评分）

| 维度（题面） | 本作品的可核验证据 | 未覆盖/风险 |
|---|---|---|
| 实际效果 40（完成度/正确性/完整性/可核验性） | 3 个正向案例 `complete` + 5/5 preflight；7 页内容页角色齐全；数字逐 token 回查；真实 PDF/PNG | 未在官方隐藏案例运行；不自动套模板；不嵌图 |
| 使用增益 25（质量/效率/可验证） | 管线确定性、单案例 12–14 s、失败路径有明确退出码；13 个检查块可复跑 | **没有 base-agent 对照记录**，无法证明「增益」；不声称超过基线 |
| 创新增益 15（新能力/方法/证据） | 「角色—主张—要点—备注—来源」IR + 页级连续子串锚定 + 机械 preflight 决定 status + 版本重跑断言 + 真实渲染记录 | 方法是工程组合，非全新算法；证据限于自建夹具 |
| 可靠体验 10（调用/稳定/异常） | 坏 JSON→2、空 slides→2、锚定失败→1、截断 pptx→1、多任务并发无串扰、40 页压力通过 | 不套模板、无页脚、不嵌图 |
| 生态贡献 10（文档/复用/分享） | SKILL.md 五节齐全、2 份 references、7 个 V3 夹具 + 7 个 V2 回归文件、run_tests/build_works 可复跑、包体远低于限制 | 无公开仓库/GitHub 链接；未做社区分享 |
| GitHub 附加 5 | — | **未提供**：无真实公开链接，未创建 `GITHUB_URL.txt`，按 0 分计 |

## 六、自动核验命令（可复跑）

```powershell
python tests/build_works.py        # 重建 3 正向 + 1 负例（含真实渲染）
python tests/run_tests.py          # 13 个检查块；期望 13/13 PASS、0 FAIL
python ..\Final_Benchmark\stress_harness.py --scripts skill\scripts --kind pptx `
  --out tests --label ch07 --shared ..\Shared_Skills    # 期望 9/9 PASS
```

期望输出摘要：

- `tests/test_v3_output.txt`：`案例/检查块：13/13 PASS`、`断言：233 PASS / 0 FAIL / 7 INFO`、`总体结论：PASS`
- `tests/stress_output.txt`：`SUMMARY ch07 (pptx): 9/9`

## 七、未完成/无法确认事项（明确列出）

1. **未提交**：没有 `playground submit` 轨迹，本会话不生成也不伪造轨迹。
2. **无 GitHub 链接**：不编造 `GITHUB_URL.txt`。
3. **官方隐藏案例未公开**：`case.json` / `output_contract` 字段名未知，无法验证平台侧逐字段对齐。
4. **平台容器内未实跑**：本地 Windows 通过；`/app/work`、`/app/output` 路径映射未验证。
5. **模板一致性未实现**：不自动套用组织方母版/版式；见 §三 #20。
6. **图表未自动嵌入**：只写文字定位，不生成占位图。
