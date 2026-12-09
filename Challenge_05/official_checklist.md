# 官方要求核对表（CH05 Graphical Abstract / V3）

对照依据：`official_tasks/CH05_graphical-abstract-7030fff2/task.md`（题面 + Harbor 技术提交约定 + 组织方输入修订）。逐项给出**本地证据**与**未验证项**，不把本地通过写成官方通过。

- 状态：**已完成作品 / 已通过验收（本地） / 未提交**
- 核对时间：2026-12-09
- 官方隐藏案例：**未公开**，本地无 `/input/case.json`，因此官方 3 案例的实际运行结果无法核对。

---

## 一、Skill 提交要求

| # | 官方要求（task.md） | 状态 | 证据 |
|---|---|---|---|
| 1 | 创建 `/app/submission/SKILL.md`，frontmatter 的 `name`/`description` 有效 | ✅ 本地具备 | `skill/SKILL.md` L1–3：`name: graphical-abstract`，description 单行完整 |
| 2 | 写清用途、适用条件、调用方式、输入输出、异常处理 | ✅ | `SKILL.md` §Workflow（L18）、§Validation（L111）、§Failure modes（L128）、§Hard constraints（L140）、§Budget（L162） |
| 3 | 实际使用的提示/规则/处理流程 | ✅ | 5 条硬约束 + 四步流程 + 四要素/数字锚定规则 |
| 4 | 运行必需的脚本与资源；写清版本、安装、路径、来源、使用条件 | ✅ | `scripts/` 10 个 `.py`；`SKILL.md` §Budget 写明 Python ≥3.9、matplotlib ≥3.6、无网络依赖；脚本与 `Shared_Skills/` 字节一致 |
| 5 | 完整调用步骤、输入输出解释、关键方法、限制、失败处理、自查方法 | ✅ | `SKILL.md` 四步命令 + §Validation 表格 + §Failure modes 8 类 + §Budget |
| 6 | 最小调用示例（至少一组输入/调用/示意输出，**须标明为示例**） | ✅ | `SKILL.md`「最小调用示例（示例（synthetic），非正式案例结果）」，本地实跑四步 rc=0，SVG 16 `<text>` |
| 7 | 不得用预制答案代替实际运行；正式产物不得进 Skill | ✅ | `skill/` 仅 11 个文件（SKILL.md + 10 脚本），无 spec/图片/result.json；`works/`、`tests/` 独立存放 |
| 8 | 资源限制：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink | ✅ 实测 | 11 文件 / 72,262 B；最大 14,590 B；无 symlink |
| 9 | 不提交预置的正式测试输出 | ✅ | 本地案例均在 `works/`，`skill/` 无产物；测试夹具在 `tests/`，均标注 synthetic |

## 二、Skill 运行输出要求（每案例）

| # | 要求 | 状态 | 证据 |
|---|---|---|---|
| 10 | 返回结构化结果：输入标识、主结果、证据/来源定位、运行状态、不确定性 | ✅ | `works/*/result.json`：`case_id`、`status`、`files`、`counts`、`roles`、`layout`、`truncated_panels`、`verification`、`source_anchoring`、`limits` |
| 11 | 可编辑源文件（分层、实体/关系/图例/数据映射正确） | ✅ | `figure.svg`（`svg.fonttype="none"`，文字为 `<text>`；面板分组 `axes/line2d/patch`）；每案 SVG 9–21 KB |
| 12 | 导出件：格式、尺寸、分辨率、字体、色彩检查 | ✅ | PNG 300 dpi（pHYs 实测 300）、PDF 完整、SVG 文本可编辑；尺寸由 `export.width_in/height_in` 固定；4 案实测尺寸见 `final_report.md` §2 |
| 13 | 来源与修改记录：元素来源、版本、数据映射、人工确认 | ✅（机械层） | `provenance.json` 逐 panel `source`、`spec_sha256`、`layout`、`truncated`；`source_check.json` 逐 panel 锚定 + 数字锚定；`preflight.json` 逐项检查 |
| 14 | 材料缺失、无法判断、运行失败分别说明 | ✅ | `result.json.limits` / `notes`；负例 `case_pvk_negative` 明确 `all_anchored=False`；失败用例见 `tests/test_v3_output.txt` |

## 三、Harbor 运行时约定

| # | 约定 | 状态 | 说明 |
|---|---|---|---|
| 15 | 输入 `/input/case.json` + `task.md`；工作 `/app/work`；产物 `/app/output` | ✅ 设计符合 | `SKILL.md` 全部命令使用 `/app/work`、`/app/output`；Skill 安装在 `/skills/weekly-skill` |
| 16 | `result.json` 含全部 `output_contract` 字段与 `case_id` | ⚠️ 本地模拟 | `assemble_result.py --contract /input/case.json` 原样透传 `output_contract`；官方字段名未公开，本地无法核对完整性 |
| 17 | 可编辑 Office/幻灯片/图示需真实 PDF/PNG 预览 | ✅ 非 Office 场景 | 本 Skill 不产 Office；SVG/PNG/PDF 三态同源导出，PNG/PDF 可直接检视 |
| 18 | 执行预算：64 model requests / 900 s / 16384 tokens | ✅ 余量充足 | Skill 本身 0 次生图模型调用；单案渲染 1.5–2.4 s（stress 实测） |
| 19 | 模型/来源/版本/预算/轨迹由平台记录，不虚构分数 | ✅ | 本报告不写官方分数；所有数字来自本地运行日志 |
| 20 | 运行产物可为二进制，独立保留 | ✅ | `figure.png/pdf` 保留在 `works/` |
| 21 | 官方 3 案例 ×3 次 ×（基础/Skill）对照 | ❌ 无法执行 | 隐藏案例未公开；本地无白板与官方 harness 运行记录 |

## 四、官方资源与服务（如实标注）

| 资源 | 官方清单 | 本地状态 | 本 Skill 处置 |
|---|---|---|---|
| `scientific-python` | 有 | ✅ Python 3.11.9 / matplotlib 3.8.2 | 直接使用 |
| `font-discovery` | 有 | ❌ 本地无此服务 | 用 `matplotlib.font_manager` 探测；Microsoft YaHei / Noto Sans SC / SimHei 实测可用，无缺字告警 |
| `office-renderer` | 有 | ❌ 本地无此服务 | 本 Skill 不产 Office 文件，无需该服务；SVG/PNG/PDF 由 matplotlib 直接导出 |
| `pdf-text-tool` / `pdf-render-tool` | 有 | ⚠️ 本地未提供 | 文本材料直接读；PDF 材料需在官方环境抽取后再锚定（`SKILL.md` 已注明） |
| `official-deepseek-harness` | 有 | ⚠️ 未运行 | 无隐藏输入；接口按 `task.md` runtime contract 设计 |

补充：本题 `task.md` 指向 `environment/resources.yaml`，但本地 `official_tasks/CH05_graphical-abstract-7030fff2/` 仅有 `task.md`、`challenge.json`、`config.json`，**该 yaml 未提供**；上表以平台规则采集表为准。

## 五、评分维度核对（证据映射，非官方得分）

| 维度（满分） | 本地证据 | 自评（非官方） |
|---|---|---|
| 实际效果 40（完成度 15 / 正确性 15 / 完整性 5 / 可核验 5） | 5 案均有四要素与三态导出；22 个正向 panel 来源 100% 锚定、75 个数字 100% 命中；`provenance`/`preflight`/`source_check` 可逐项复核 | 完成度与可核验性强；正确性受限于合成材料，未过官方 judge |
| 使用增益 25（质量 15 / 效率 5 / 可验证 5） | 单案 1.5–2.4 s 全管线；V2→V3 新增 5 类机械闸门；无官方对照白板 | 效率与稳定性有实测；相对基础 Agent 的增益**无法量化**（未做官方对照） |
| 创新增益 15（能力 5 / 方法 5 / 证据 5） | 结构化 panel→确定性版式；来源+数字双锚定；截断登记；PNG/PDF 结构完整性；字节级复现 | 方法层创新明确；视觉表现力非创新点 |
| 可靠体验 10（易用 3 / 稳定 4 / 异常 3） | 74/74 测试、9/9 stress；非法 JSON/空 panels/截断/缺角色/编造数字均有确定退出码 | 本地强；官方字体与服务环境未实测 |
| 生态贡献 10（文档 3 / 复用 4 / 推广 3） | `SKILL.md` 全流程 + 最小示例 + 失败模式；脚本共享；夹具可复用 | 文档与复用性好；无公开仓库链接，推广受限 |

## 六、GitHub 附加分

| 项 | 状态 |
|---|---|
| 公开作品链接（+5） | ❌ **未提供**。本地无可用公开仓库地址，未创建 `GITHUB_URL.txt`，不编造链接；该项按 0 分计 |
| 提交目录根 `GITHUB_URL.txt` | 未创建（同上） |

## 七、结论

- 本地可核对项：**全部通过**（Skill 结构、资源限制、四步流程、5 案例、74 项测试、9 项压力测试）。
- 官方不可核对项：隐藏 3 案例、`output_contract` 字段、官方 judge、`font-discovery`/`office-renderer` 实际可用性。
- 最终状态：**已完成作品 / 已通过验收（本地） / 未提交**。
