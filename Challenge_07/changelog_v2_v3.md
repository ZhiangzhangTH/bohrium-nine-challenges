# V2 → V3 变更记录 — Challenge 07（学术 PPT 生成与编辑）

> 对照对象：`bohrium/Bohrium_Round2/Challenge_07/`（V2）与本目录（V3）。
> 原则：**共享脚本零修改**（10 个 `.py` 逐字节一致），改动集中在 Skill 文档、工作流约束、测试与证据链。
> 日期：2026-12-09。

## 0. 一句话总结

V2 证明了「spec → 原生 pptx → 机械校验 → result.json」这条链路能跑；
V3 补上三件 V2 缺的东西：**真实渲染预览**、**可核验的页级内容纪律**、**覆盖异常/版本/并发的回归测试**，
并把「哪里做不到」写进 SKILL.md 与四份报告，而不是留在口头。

## 1. 主要变更

| # | 维度 | V2 | V3 | 动机 |
|---|---|---|---|---|
| 1 | 案例主题 | 4 个 Transformer 夹具（`case_deck` / `case_complex` / `case_number_check` / `case_version_edit`） | 3 个新领域正向：GW150914（物理）、BNT162b2（医学）、ResNet（视觉）+ 1 个负例（伪造来源） | 避免「只会做 Transformer」；覆盖实验/临床/方法三类论文 |
| 2 | 渲染 | 明确写「本环境无 LibreOffice，脚本只做结构构建，不渲染 PDF」；`evidence.renderer_available=false` | 发现并接入 **PowerPoint 16.0 COM**，每个案例真实导出 8 页 PDF + 8 张 PNG；新增 `render_check.json`；SKILL.md 写明平台 `office-renderer` 优先、本地 COM 备用、都没有则 `renderer_available=false` | 官方要求「可编辑 Office 产物须有真实渲染预览」；V2 完全没有预览 |
| 3 | 平台工具适配 | 未提 | `references/platform_tools.md`：`office-renderer` / `font-discovery` / `pdf-render-tool` 的平台用法与本机实测（三者命令均不存在；COM/字体枚举/PyMuPDF 替代） | 不伪造缺失软件状态；让平台运行时知道该调什么 |
| 4 | SKILL.md 结构 | 有 Workflow/Validation/Failure modes/Hard constraints/Budget，但无平台工具节、无示例、无包体实测 | 五节保留并重写；新增「输入与输出」「数据契约」「官方工具适配」「最小调用示例（示例（synthetic））」「已知限制」「目录结构」「包体实测」 | 官方提交材料要求「用途/适用条件/调用方式/输入输出/异常处理/示例」齐全 |
| 5 | 数字门禁 | V2 未把 slide 数字纳入校验（`verify_sources` 只查 `panels`） | SKILL.md 明确披露该限制，并给出 PPTX 专用「数字回查」一行命令；`tests` 的 `numbers_in_material` 对 3 个案例 151 个 token 逐字回查 | 数字抄错是题面点名的失败模式；不能让「preflight 全过」掩盖它 |
| 6 | 版本编辑 | V2 有 `case_version_edit` 夹具，但断言以「页数与内容存在」为主 | 新增 v1/v2 成对夹具：新内容生效、**旧字符串不残留**、未改页逐行一致、同 spec 重建 `slides_text` 字节一致 | 「改一页顺手改坏其他页 / 旧内容残留」是题面点名的失败模式 |
| 7 | 备注分离 | V2 检查 `has_notes` | 读取 pptx `notes_slide` 逐页比对：notes 写入正确、不进入 `slides_text.txt`、不等于 bullets 拼接、封面无备注 | 备注与正文混在一起是常见退化 |
| 8 | 异常测试 | V2：坏 JSON、空 slides、坏来源 | V3 增加：**截断 pptx → validate rc=1**、**多任务顺序 + 并发**、**works 全量审计**、**角色/密度规则**、**真实渲染检查** | 覆盖题面点名的「导出裁切/产物损坏/多轮迭代」 |
| 9 | 测试规模 | 6 个用例、1 个 `run_tests.py`、`test_output.txt` 25,716 B | 13 个检查块、233 条断言、7 条 INFO、`test_v3_output.txt`；新增 `build_works.py`、7 个 V3 夹具、7 个 V2 回归文件 | 让「通过」可被逐条复核，而不是一句结论 |
| 10 | 压力测试 | V2 未跑官方 harness | `stress_harness.py --kind pptx` **9/9 PASS**（40 页、跨领域、坏 JSON、缺文件、截断、多任务、drift） | 官方固定压力套件，必须真实跑 |
| 11 | 包体 | V2 未实测 | 14 文件 / 94,618 B / 最大 21,329 B / 0 symlink / 全 UTF-8；`package_audit` 每次自测重算 | 官方限制 50 文件 / 500KB / 2MB |
| 12 | 文档 | `SKILL.md` + README + test_log + diagnosis + acceptance_checklist | 四份报告：`final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md`；`works/README.md` + 每案例 README | 评审需要「证据在哪、限制是什么」 |

## 2. 共享脚本：零修改（重要）

V2 与 V3 的 `scripts/` 都是同一组 10 个文件：

```text
assemble_result.py  build_pptx.py  extract_pdf.py  fig_common.py  inspect_template.py
render_abstract.py  render_chart.py  render_schematic.py  validate_outputs.py  verify_sources.py
```

V3 的 `tests/run_tests.py` 每次运行都用 sha256 对比 `skill/scripts/` 与 `../Shared_Skills/`，
`stress_harness.py` 的 `drift` 项再做一次独立对比，结果均为 **identical**。

因此 V3 的改动**不是**靠改脚本「调过」测试；脚本的已知限制（不渲染、不套模板、不嵌图、数字只查 panels）
全部保留并在文档中披露。

## 3. 新增/修改的文件

| 路径 | 类型 | 说明 |
|---|---|---|
| `skill/SKILL.md` | 重写 | 五节 + 数据契约 + 平台工具 + 示例 + 已知限制 + 包体 |
| `skill/references/slide_grammar.md` | 新增 | 页序、标题、要点、备注、来源、版本编辑、错误对照 |
| `skill/references/platform_tools.md` | 新增 | office-renderer / font-discovery / pdf-render-tool 的平台与本地实测 |
| `skill/tools/render_preview.ps1` | 新增 | PowerPoint COM 真实渲染；rc=0/3/2/1；写 `render_check.json` |
| `skill/scripts/*.py` | 原样复制 | 10 个，逐字节一致 |
| `works/gw150914/` | 新增 | 物理案例（8 页） |
| `works/bnt162b2/` | 新增 | 医学案例（8 页） |
| `works/resnet/` | 新增 | 视觉案例（8 页） |
| `works/gw150914_bad_source/` | 新增 | 负例：伪造来源 → partial |
| `works/README.md`、`works/build_report.json` | 新增 | 案例总表与每步 rc/耗时 |
| `tests/run_tests.py` | 重写 | 13 个检查块 |
| `tests/build_works.py` | 新增 | 重建 works（含真实渲染） |
| `tests/fixtures/*` | 新增 | 7 个 V3 夹具 |
| `tests/v2_regression/*` | 新增 | V2 的 6 个 case + 材料原样复制 |
| `tests/test_v3_output.txt`、`stress_output.txt`、`stress_ch07.json` | 新增 | 实测日志 |
| `final_report.md` 等 4 份 | 新增 | 交付报告 |

## 4. 被 V3 纠正的 V2 说法

| V2 说法 | V3 实测 | 处理 |
|---|---|---|
| 「本环境无 LibreOffice，脚本只做结构构建，不渲染 PDF」 | LibreOffice 确实没有，但 **PowerPoint 16.0 COM 可用**，能真实导出 PDF/PNG | V3 增加渲染步骤与 `render_check.json`；不再说「无法渲染」 |
| 「`renderer_available=false` 表示没有渲染器」 | 该字段是 `build_pptx.py` 的硬编码能力标志，与运行环境无关 | V3 明确区分：`evidence.json` 是构建器标志，`render_check.json` 才是渲染结论 |
| V2 的版本编辑测试 | 只验证「改了能生效」，未验证旧内容不残留与确定性 | V3 增加旧字符串不存在、未改页一致、重建字节一致 |
| V2 的「数字核对」 | 仅 `case_number_check` 一个夹具，且 `verify_sources` 实际不检查 slide 数字 | V3 对 3 个案例全量回查，并在 SKILL.md 披露共享脚本的限制 |

## 5. 保留未修的已知问题

| 问题 | 状态 | 原因 | 影响 |
|---|---|---|---|
| 不自动套用组织方模板 | 未修 | `build_pptx.py` 固定默认空白版式；改它违反「脚本逐字节一致」 | 模板约束维度不达标 |
| 不自动嵌入论文图表 | 未修 | 构建器只写文本；无图表数据绑定 | 图表插入维度不达标 |
| `result.json.files` 只列 4 个白名单文件 | 未修 | `assemble_result.py` 固定列表 | `slides_text.txt`/PDF 不在 files 里 |
| `result.json.roles` 对 pptx 为空 | 未修 | 该字段读 `panels`，pptx 无 panels | 角色需从 spec/标题读取 |
| 数字门禁不在主脚本 | 未修 | `verify_sources.py` 只查 `panels[].points` | 依赖额外命令/测试 |
| 无自动逐页 diff | 未修 | 共享模块无 diff 工具 | 版本对比靠保留 spec + 断言 |
| 无页脚/页码 | 未修 | 构建器不写 | 需后处理 |

## 6. 指标对比（只列可核实的）

| 指标 | V2 | V3 |
|---|---|---|
| 正向案例 | 4（全部 Transformer） | 3（物理/医学/视觉，均非 Transformer） |
| 负例 | 2（空 slides、坏来源） | 1（伪造来源；截断产物移到 tests） |
| 每案例必需文件 | 6 | 6 + `presentation.pdf` + 8 PNG + `render_check.json` |
| 真实渲染 | 无 | 4/4 案例，PDF 8 页 + PNG 8 张 |
| 自测检查块 | 1 个脚本、6 用例 | 13 个检查块、233 条断言 |
| 压力测试 | 未跑 | 9/9 PASS |
| SKILL.md 节数 | 5 节 | 5 节 + 数据契约/平台工具/示例/限制/包体 |
| 包体 | 未实测 | 14 文件 / 94,618 B / 21,329 B max |

（V2 的 `test_output.txt` 为 25,716 B、`example_output/` 4 个目录，均可在 V2 目录直接核对；V2 未跑 stress，故不列其压力结果。）
