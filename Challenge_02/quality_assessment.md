# 质量评估（五维度，仅证据/缺证据，不编分数）

> 评估对象：`Bohrium_Final_Submission/Challenge_02/` V3。
> 原则：**不给出任何分数、等级或名次推测**。只回答「有什么可复核证据」「缺什么证据」。
> 证据强度：强（真实运行 + 可复跑 + 机器可读）/ 中（真实运行但覆盖有限）/ 弱（仅结构或单点）/ 无（未做）。

## 总览

| 维度 | 证据强度 | 一句话结论 |
|---|---|---|
| 实际效果 | 中 | 本地 4 类图 + 1 负例走通完整链路，但官方固定案例与人工科学判断缺失 |
| 使用增益 | 无 | 未做基础 Agent vs Skill Agent 的同输入对照，不能声称增益 |
| 创新增益 | 中偏弱 | 有确定性渲染/来源锚定/脚本 status 等实现，但缺与现有方案的对照证据 |
| 可靠体验 | 强（本地） | 8/8 测试、10/10 压力测试、异常路径均有实测；环境覆盖单一 |
| 生态贡献 | 中 | 文档与脚本可复用，但无外部复用记录、无公开链接 |

---

## 1. 实际效果

### 有证据

- **完整链路真实走通**：`works/<case>/run_log.txt` 记录 `verify_sources → render_chart → validate_outputs --kind chart → assemble_result` 的真实退出码。4 个正向案例均为 `0/0/0/0`，`preflight` 10/10，`result.status=complete`。
- **图元与源数据有映射**：每个案例 `spec.json` 的每个 series/热图行带 `source`；`source_material.txt` 含对应表名/字段/行号/数值；`verify_sources.py` 实测 `all_anchored=true`，`provenance.json` 实体数与 spec 一致。
- **数据编码由脚本完成**：`render_chart.py` 直接使用 `values`/`errors`/`matrix`，模型没有手写坐标；`figure.svg` 保留可编辑 `<text>`（bar 17、heatmap 50、line 19、scatter 16 个）。
- **导出件可打开/可检查**：PNG 实测 300 dpi（1920×1260、1800×1380、1920×1260、1740×1260）；PDF 结构完整（`%PDF` + `%%EOF`）；SVG 为真矢量。
- **完整性**：每正向案例含 `figure.svg/png/pdf` + `provenance.json` + `preflight.json` + `source_check.json` + `result.json`，`result.json` 由 `assemble_result.py` 生成（`run_log.txt` 可见）。
- **负例可核验**：`negative_missing_source` 图件有效但 entity `source=UNSPECIFIED`；`verify_sources` 退出 1、`all_anchored=false`，`validate` 退出 1（preflight 9/10），`result.status=partial`，说明「图画得出来」不等于「来源可回溯」。
- **可复跑**：`works/build_works.py` 与 `tests/run_tests.py` 均为一键脚本，`MANIFEST.json` 记录逐文件 SHA-256。

### 缺证据 / 不能声称

- **官方 3 个固定案例未运行**：本机没有 `/input/case.json`；本地夹具是 synthetic，不能代表官方评分案例。
- **无人工/LLM Judge 的科学正确性判定**：没有专家核对基因/蛋白命名、统计含义、显著性标注是否成立；`validate_outputs.py` 明确只做机械一致性。
- **无像素级几何反解**：没有从 PNG 反解柱高/点位置与 `values` 做独立比对；「数值画对」目前的证据是「脚本按 spec 原值绘制 + spec 来自源表」，不是独立测量。
- **无真实 figure03 生物源材料**：题面提到的 primary biological sources 未提供，无法验证与原文一致。
- **无投稿级色彩空间检查**：未测 ICC/sRGB；未验证期刊模板字号/线宽/留白规范。
- **无多面板组合图**：题面允许但本 Skill 只覆盖单图 bar/line/scatter/heatmap；`render_schematic`/`render_abstract` 未纳入本图型交付。

## 2. 使用增益

### 有证据

- **结构上可减少手工环节**：数值由脚本绘制、`result.json` 由脚本组装、来源由脚本门禁，理论上减少「手填 JSON / 手改数值 / 来源漏写」三类返工。
- **可复现步骤固定**：四段命令 + `build_works.py` + `run_tests.py`，同一环境下可重复执行并得到相同退出码与检查结果。

### 缺证据 / 不能声称

- **没有基础 Agent 对照**：未在相同输入、相同数据版本、相同导出参数下运行「不加载 Skill 的 Agent」，因此无法证明质量、标注完整性或可编辑性相对提升。
- **没有效率数据**：未记录从输入到成图的耗时、人工改图条目、重绘轮次；不能声称效率提升。
- **没有公平对照记录**：无同输入轨迹、无 whiteboard、无评分对照。
- **结论**：使用增益维度在本交付中**没有可支撑的证据**，只能描述设计意图，不能量化或断言。

## 3. 创新增益

### 有证据

- **确定性渲染 + 原值绘图**：`render_chart.py` 不使用模型生成的坐标，柱高/点位置/误差线/色阶由 spec 数值直接驱动。
- **图元→源数据双向定位的基础**：`spec.data_mapping` 记录 glyph↔field↔categories；`provenance.json` 记录每个实体/关系的 source；`source_material.txt` 使 source 可机械定位。
- **来源锚定门禁**：`verify_sources.py` 在渲染前拒绝缺失/`UNSPECIFIED`/材料中找不到的 source（V3 共享模块还增加了 `--strict-numbers` 对 panel points 数值的检查）。
- **脚本决定状态**：`assemble_result.py` 用真实 `preflight` + `source_check` 决定 `complete/partial`，避免模型乐观自评。
- **导出完整性检查**：V3 共享 `validate_outputs.py` 新增 PNG `IEND` 与 PDF `%%EOF` 结构检查，能识别截断产物（T5 实测）。
- **中文标注与字体回退**：`fig_common.configure_matplotlib()` 将 Microsoft YaHei / SimHei / Noto Sans CJK SC 等排在 DejaVu Sans 前；本地 PNG 实测中文正常。
- **可编辑矢量**：`svg.fonttype="none"` 保留 `<text>`，不是转曲路径。

### 缺证据 / 不能声称

- **没有与通用绘图库/现有模板的对照实验**：未证明上述能力相对 matplotlib 直接调用、Excel/Origin、现有 Skill 的边界与增量。
- **没有创新性检索**：未做现有方案的系统对比，不能声称「基础 Agent 不具备」。
- **双向映射只做到「图元→字段」的声明层**：没有实现从图上坐标反查数据行的交互工具；`data_mapping` 是静态记录。
- **无用户/评审反馈**：没有第三方试用记录证明方法改进有效。

## 4. 可靠体验

### 有证据

- **回归测试 8/8**（`tests/test_v3_output.txt`）：
  - V2 bar/heatmap 回归：V2 的 8 项检查全部保留，新增 2 项完整性检查通过；PNG 尺寸/DPI 与 V2 一致，SVG 文字数一致。
  - 非法 JSON：退出 2，无 traceback，无产物。
  - 长度不符：退出 2，错误信息明确，无产物。
  - 截断 PNG：validate 退出 1，`all_pass=false`。
  - 多任务连续：3 条管线顺序执行，`case_id` 各自正确，`spec_sha256` 互异，无标题泄漏。
  - 热图 matrix：显式校验 5×4 结构、标签数、数值类型。
  - 来源缺失：verify 退出 1，result 为 partial。
- **压力测试 10/10**（`tests/stress_output.txt`）：4 个 basic、incomplete、malformed、missing_file、corrupted、multi、drift 全部通过；`chart_long` 覆盖 8 series × 15 categories。
- **异常输入有明确退出码**：2 = 输入/规格错误，1 = 预检失败，0 = 成功；`result.json` 的 `limits` 记录 partial 原因。
- **可重复**：同一夹具重复运行结果一致（V2 回归 PNG 尺寸/DPI、SVG 文字数一致；`spec_sha256` 稳定）。

### 缺证据 / 不能声称

- **环境覆盖单一**：只在当前 Windows + Python 3.11.9 + matplotlib 3.8.2 验证；未在 Linux/macOS、不同 matplotlib 版本、无 CJK 字体环境实测。
- **数据规模有限**：压力测试最大 8×15（chart_long），未测 10^4 行、超长标签、大量缺失值、空值/NaN 的真实数据。
- **图型覆盖有限**：boxplot、多面板组合、双 Y 轴、对数轴未实现/未测试。
- **并发/中断**：未测并发写同一输出目录、进程中断后的半成品恢复。
- **字体发现工具缺失**：官方 `font-discovery` 未运行；本地只用 `matplotlib.font_manager` 与人工看图，不能保证其他环境一致。
- **Office 分支未测**：`office-renderer` 缺失，pptx 预览路径未验证。

## 5. 生态贡献

### 有证据

- **文档完整**：`SKILL.md` 含用途、适用/不适用、输入输出、Workflow、Validation、Failure modes、Hard constraints、Budget、最小示例；四份报告覆盖交付、官方条款、质量、变更。
- **资源可复用**：10 个脚本与 Shared_Skills 逐字节一致；`works/build_works.py`、`tests/run_tests.py`、`tests/package_audit.py` 可独立运行；夹具与材料齐全。
- **可核验的示例**：最小示例明确标注「示例（synthetic）」，不冒充正式案例；`works/` 明确标注本地 synthetic 证据。
- **包体合规**：11 文件、最大 14,590 B、合计 72,746 B、无 symlink、纯 UTF-8，满足官方资源限制。
- **可分享的校验经验**：来源锚定、脚本组装 status、PNG/PDF 完整性检查、V2 回归方法均写入文档与测试。

### 缺证据 / 不能声称

- **无外部复用记录**：没有其他用户/Agent 实际调用并反馈。
- **无 GitHub 公开链接**：未创建 `GITHUB_URL.txt`，无法证明「评审无需登录即可打开」。
- **无社区推广**：没有发布、讨论、issue、引用等生态证据。
- **无版本化发布流程**：只有本地目录与 `changelog_v2_v3.md`，没有 tag/release。

---

## 结论（不带分数）

- **可强支撑**：本地管线可运行、可复跑、异常可拦截、包体合规、V2 行为未回退。
- **只能弱支撑**：实际效果的「科学性」、创新增益的「相对优势」、生态贡献的「可分享价值」。
- **完全无证据**：使用增益（无 A/B 对照）、官方隐藏案例表现、平台评分、GitHub 附加分。

任何将上述弱/无证据项写成「已提升」「已获奖」「高分」的表述都不符合本交付的诚实要求。
