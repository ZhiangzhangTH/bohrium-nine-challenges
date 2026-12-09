# 官方题面逐项核对表（Challenge 02 V3）

> 依据：`official_tasks/CH02_challenge-1bd90d8a/task.md`（下文「§」与行号均指该文件）。
> 状态含义：**满足** = 有本地实测证据；**部分** = 机制/部分证据具备但缺关键证据；**未运行/未确认** = 官方输入或平台环境不可见；**未提交** = 客观未做，不用文字冒充。
> 本表不预测分数；官方 3 个固定案例与 `output_contract` 未公开，凡涉及它们的项一律标「未运行/未确认」。

## A. 题目范围与目标（§1）

| # | 题面条款 | 要求 | 本交付证据 | 状态 |
|---|---|---|---|---|
| A1 | §1 第 8–13 行 | 围绕科研数据图表制作可被 Agent 调用的 Skill；在组织方 3 个固定案例上实际完成任务 | `skill/SKILL.md` + `skill/scripts/` 已交付；本地 5 个 synthetic 案例实测。官方 3 案例的 `/input/case.json` 不在本机 | **部分**（机制具备；官方案例未运行） |
| A2 | §1 第 10 行 | 从材料提取实体、关系、数据和图面约束 | `works/*/spec.json` 的 `entities`、`relationships`、`data_mapping`、`export`；`source_material.txt` | **满足**（本地夹具） |
| A3 | §1 第 11 行 | 完成指定示意图、机制图、流程图或图表编辑 | 图表分支：bar / line / scatter / heatmap 四类真实渲染 | **满足**（图表分支） |
| A4 | §1 第 12 行 | 同时交付可编辑源文件和目标导出件 | 每正向案例 `figure.svg`（可编辑 `<text>`）+ `figure.png` + `figure.pdf` | **满足** |
| A5 | §1 第 13 行 | 标注每个关键元素的来源、版本和导出检查结果 | `provenance.json`（来源）、`preflight.json`（导出检查）、`run_log.txt`（退出码）；版本以 `generated_at` + `spec_sha256` 标识，**没有独立的人工确认字段** | **部分** |
| A6 | §1 第 15 行 | 同时处理数据→图元、样式、标注校验、源数据对应与可编辑源文件 | 脚本按 spec 原值绘制；`data_mapping` 记录 glyph↔field；`verify_sources` 锚定；SVG 保留文字 | **满足**（本地） |
| A7 | §1 第 19 行 | 三件判断：图元能回到源字段；标注/图例与数据一致；交付可编辑、可复核、可投稿 | `provenance.json` + `source_check.json` + SVG 文字；图例由 `series` 顺序生成。**未做**像素级几何反解与人工投稿审查 | **部分** |
| A8 | §1 第 21–28 行 | 五个可选方向中选一个明确问题 | 选择「数据图表生成 + 标注校验 + 源数据关联 + 可编辑导出」，不承担统计方法选择 | **满足**（范围选择） |
| A9 | §1 第 30 行 | 形成真实运行、独立验证、持续改进的最小成果 | 四段脚本真实运行；`tests/run_tests.py` 独立复跑；`works/build_works.py` 可重建 | **满足** |
| A10 | §1 第 32 行 | 平台固定 3 案例、基础 Agent vs Skill Agent 对照、白板比较 | 平台侧职责；本机无官方案例、无白板、无对照轨迹 | **未运行/未确认** |

## B. 评分维度（§2，只列证据，不自评分数）

| # | 题面条款 | 考察内容 | 本交付证据 | 状态 |
|---|---|---|---|---|
| B1 | §2 第 40 行 | 实际效果 40：完成度/正确性/完整性/可核验性 | 4 正向案例 `status=complete`、preflight 10/10；负例按预期 `partial`；每案例六类 JSON 齐全 | **部分**（本地证据；官方案例与人工科学判断缺失） |
| B2 | §2 第 41 行 | 使用增益 25：相对基础 Agent 的质量/效率提升，公平对照 | **没有**做同输入的基础 Agent vs Skill Agent 对照，**没有**耗时/改图条目统计 | **未运行/未确认** |
| B3 | §2 第 42 行 | 创新增益 15：新增能力、方法改进、创新证据 | 确定性渲染、图元→source 映射、来源锚定门禁、脚本组装 status、PNG/PDF 完整性检查；**未做**与通用绘图库/现有方案的边界对照实验 | **部分** |
| B4 | §2 第 43 行 | 可靠体验 10：触发、稳定性、异常处理 | `tests/test_v3_output.txt` 8/8；`tests/stress_output.txt` 10/10；非法 JSON/缺文件/长度不符/截断 PNG/来源缺失均有实测处置 | **满足**（本地单一环境） |
| B5 | §2 第 44 行 | 生态贡献 10：文档、复用、分享 | SKILL.md 含输入输出、Workflow、Validation、Failure modes、Hard constraints、Budget、最小示例；scripts 可复用；**缺**外部复用记录与公开链接 | **部分** |
| B6 | §2 第 46 行 | 质量与增益以实际运行证据为依据，文字自述不能替代 | 所有结论均指向 `run_log.txt`、`preflight.json`、`test_v3_output.txt`、`stress_output.txt`、`package_audit_output.txt` | **满足**（证据形式） |
| B7 | §2 第 48 行 | GitHub 公开链接最高 +5；缺交或无效得 0 | 无真实公开仓库链接；**未创建 `GITHUB_URL.txt`**，未编造 URL | **未提交**（该项按 0 计） |

## C. 提交材料（§3 第 54–62 行）

| # | 题面条款 | 要求 | 本交付证据 | 状态 |
|---|---|---|---|---|
| C1 | §3 第 56 行 | Skill 本体：`SKILL.md` + 实际提示/规则/流程；写清用途、适用条件、调用方式、输入输出、异常处理 | `skill/SKILL.md`：frontmatter `name`/`description`；适用/不适用；四段调用；Failure modes 表 | **满足** |
| C2 | §3 第 59 行 | 运行必需的脚本/配置/模板/词表；写清版本、安装、路径、来源、使用条件 | `skill/scripts/` 10 个 `.py`，与 `Shared_Skills` 逐字节一致（SHA-256 审计）；依赖 matplotlib/numpy 已写明 | **满足** |
| C3 | §3 第 60 行 | 使用与方法说明：完整步骤、输入输出、关键方法、适用场景、限制、失败处理、自查方法 | `SKILL.md` 的 Workflow/Validation/Failure modes/Hard constraints/Budget + 四份报告 | **满足** |
| C4 | §3 第 61 行 | 最小调用示例：至少一组输入、调用方式、示意输出；示意输出须标明为示例 | `SKILL.md` 末节「Minimal call example（示例（synthetic））」含 spec、四条命令、预期输出，明确非正式案例 | **满足** |
| C5 | §3 第 61 行 + Harbor 第 82 行 | 不能用预制答案代替实际运行；正式测试输出不进 Skill | `skill/` 仅 11 个文本文件（SKILL.md + 10 .py），无 png/pdf/svg/pptx；`works/` 与 `skill/` 分离 | **满足**（包体审计） |

## D. Skill 运行后的输出要求（§3 第 63–71 行）

| # | 题面条款 | 要求 | 本交付证据 | 状态 |
|---|---|---|---|---|
| D1 | §3 第 69 行 | 可编辑源文件：分层源文件，实体/关系/图例/数据映射正确 | `figure.svg` 保留可编辑 `<text>`（bar 17、heatmap 50、line 19、scatter 16）；`provenance.json` 记录实体/关系；图例按 series 顺序生成 | **满足**（机械层） |
| D2 | §3 第 70 行 | 导出件：目标格式、尺寸、分辨率、字体和色彩检查 | SVG + PNG（300 dpi，实测像素尺寸见报告）+ PDF；字体链与 CJK 实测；**色彩空间/ICC 未测** | **部分** |
| D3 | §3 第 71 行 | 来源与修改记录：元素来源、版本、数据映射、人工确认；异常有说明 | `provenance.json`（来源/spec hash/生成时间）、`source_check.json`、`run_log.txt`、`result.json.limits`；**无独立人工确认签名** | **部分** |
| D4 | §3 第 65 行 | 每案例返回结构化结果：输入标识、主结果、证据/来源定位、运行状态、不确定性 | `result.json`：`case_id`、`status`、`files`、`verification`、`source_anchoring`、`counts`、`limits` | **满足** |
| D5 | §3 第 73 行 | 材料缺失、无法判断、运行失败要分别说明 | 缺失：figure03 真实生物源未提供；无法判断：官方评分/隐藏案例；运行失败：本地无意外失败，负例为**预期拒绝** | **满足**（说明层面） |
| D6 | §3 第 73 行 | 参赛者无须另交 3 个正式测试案例/白板/预生成答案 | `works/` 明确标注 synthetic、本地证据、非官方案例；未冒充正式答案 | **满足** |

## E. Harbor 技术提交约定（task.md 第 79–88 行）

| # | 题面条款 | 要求 | 本交付证据 | 状态 |
|---|---|---|---|---|
| E1 | 第 82 行 | 创建 `/app/submission/SKILL.md`，frontmatter `name`/`description` 有效 | 本地 `skill/SKILL.md` 已具备；提交时需将 `skill/` 内容放入 `/app/submission/`。**尚未提交** | **部分**（结构就绪，未提交） |
| E2 | 第 82 行 | 评测器将 Skill 安装到 `/skills/weekly-skill` 后跑官方 Harness | 平台侧动作；本机无 Harness 安装与官方输入 | **未运行/未确认** |
| E3 | 第 84 行 | 运行时读 `/input/case.json` 与 `task.md`；读真实文件而非标签 | SKILL Workflow 第 1 步明确要求；本地以 `works/*/spec.json` + `input_table.csv` 模拟 | **部分**（官方输入缺失） |
| E4 | 第 84 行 | 在 `/app/work` 工作；最终产物在 `/app/output`，`result.json` 必须含原 `output_contract` 全部字段与 `case_id` | SKILL 使用 `/app/output`；`assemble_result.py` 支持 `--contract` passthrough 与 `case_id`。**`output_contract` 未公开，未猜字段** | **部分** |
| E5 | 第 84 行 | 如实记录 status、sources、uncertainty、change records | `result.json` 的 `status`/`limits`/`source_anchoring`；`run_log.txt`；本报告第 8 节；`changelog_v2_v3.md` | **满足** |
| E6 | 第 84 行 | 可编辑 Office/slide/diagram 输出应有真实渲染的 PDF/PNG 预览 | 图表分支已交付真实 PDF/PNG；Office 分支未启用（`office-renderer` 本地缺失），未声称预览 | **部分**（图表满足；Office 未验证） |
| E7 | 第 86 行 | 预算 64 model requests / 900 s / 16384 tokens per response | `SKILL.md` 的 `## Budget` 已写明；本地脚本运行不消耗模型请求；官方 Harness 预算未实测 | **满足**（文档）/ **未确认**（官方运行） |
| E8 | 第 86 行 | Skill 资源 ≤50 个 UTF-8 文本文件、单个 ≤500KB、合计 ≤2MB、无 symlink | 实测 11 文件、最大 14,590 B、合计 72,746 B、0 symlink、11/11 严格 UTF-8 | **满足** |
| E9 | 第 86 行 | 运行产物可为二进制并独立保留，不受最终 JSON 有效性影响 | `works/` 的 png/pdf 为二进制证据，与 `skill/` 分离 | **满足** |
| E10 | 第 88 行 | 实际输入文件和原论文是事实依据；不依据错误领域标签补造数据 | 本地夹具全部显式标注 synthetic；未把标签当数据；**真实 figure03 源材料缺失**，未补造 | **部分**（诚实标注；官方真实数据未取得） |

## F. 组织方具体输入修订（第 94–95 行）

| # | 题面条款 | 要求 | 本交付证据 | 状态 |
|---|---|---|---|---|
| F1 | 第 94–95 行 | `source_value_chart`：图表从实际源数据出发，主结果保留 source-value 关系 | `spec.json` 每个 series/row 带 `source`；`source_material.txt` 可定位；`provenance.json` 逐实体记录 | **满足**（本地夹具） |
| F2 | 第 95 行 | figure03 的 primary biological sources | 本机没有 figure03 源材料/原论文文件；未用标签臆造 | **未运行/材料缺失** |
| F3 | 第 95 行 | 真实可编辑 SVG/PNG/PDF，保留来源的编辑 | 四类图均产出 SVG（可编辑文字）+ PNG + PDF；重跑脚本可复现 | **满足** |
| F4 | 第 95 行 | 科学判断由 native/LLM Judge 完成，不是字面引用或导出通过 | 本报告不声称科学正确性已判定；`validate_outputs` 明确只做机械检查 | **未确认**（评审侧） |

## G. 结论

- **本地可核验的满足项**：Skill 结构、四段管线、5 个案例实测、8 项测试、10 项压力测试、包体合规、V2 回归。
- **仅部分满足**：官方固定案例、`output_contract`、真实 figure03 生物源、人工科学确认、色彩空间、Office 预览、使用增益对照。
- **未提交/未取得**：平台提交、GitHub 公开链接、官方评分与名次。
- 以上未满足项均未用推测或文字替代；对应缺口在 `final_report.md` 第 8 节与 `quality_assessment.md` 中逐条列出。
