# 质量自评（按官方五个评分维度，不给出虚构分数）

说明：官方评分由 Harbor 外部验证器结合 3 个隐藏案例、基础 Agent 对照与白板产生。
本文件**不打分、不预测分数**，只列"本地有何证据 / 缺何证据"。所有"证据"均可按
文末路径复跑；"缺证据"是当前提交无法证明的部分。

## 1. 实际效果（官方 40 分：完成度 15 / 正确性 15 / 完整性 5 / 可核验性 5）

**有何证据**

- 3 个正向案例全部 `status=complete`，每个都有 7 件交付物（SVG/PNG/PDF/
  provenance/preflight/source_check/result），四步退出码 0/0/0/0
  （`works/works_manifest.json`）。
- 实体与关系全部来自材料：`verify_sources` 对 3 个正向案例共检查 42 个元素
  （13 + 11 + 18），`n_problems=0`；负例能准确报出 `enzyme_y` 的
  `missing/UNSPECIFIED source`。
- 没有编造数值：3 个案例的 `n_numbers=0`，不存在材料外的浓度/时间点/单位。
- 方向与层级：autophagy 的 mTORC1⊣ULK1 与 AMPK→ULK1 分支、ER stress 的
  PERK/ATF6/IRE1 三分支、circadian 的 PER2–CRY1⊣CLOCK/BMAL1 负反馈，均与
  `source` 原文一致；分层案例的 6 层/5 层由 `distinct_x` 断言。
- 可核验性：`provenance.spec_sha256` 可重算；每个元素有 source；
  `preflight` 记录 required/measured（如 SVG `<text>` 13≥13、PNG DPI 300）。
- 源码保持编辑：`edit_demo` 前后两版都由同一渲染器重绘，`spec_sha256` 从
  `fbc32bd5…` 变为 `fcb66114…`，增删关系有 `change_record.json`。

**缺何证据**

- **没有官方 3 个案例与金标准图**：无法证明对 figure03 原图的实体/关系/层级
  还原正确；本地案例是自编教学材料。
- **没有专家科学复核**：`all_anchored=true` 只证明"字符串能在材料中找到"，
  不证明"抽取的事实正确"；脚本自己也注明 `not scientific certification`。
- **有环图版式缺陷**：`case_circadian` 有 3 个节点框越出画布（clock/cry1/nucleus），
  图例可能与节点重叠；箭头端点常被节点框遮住。这是实际效果的直接扣分风险，
  本地未能修复（共享脚本冻结）。
- **未处理真实 PDF 论文**：只对生成的 `figure.pdf` 做过冒烟抽取；中文论文 PDF
  的版面/表格/图注解析未验证。
- **未与基础 Agent 对照**：无法证明"比不加载 Skill 更好"。

## 2. 使用增益（官方 25 分：质量 15 / 效率 5 / 可验证 5）

**有何证据**

- 一条命令链（4 个脚本）从 spec 到 7 件交付物；`works/run_works.py` 可一键重跑
  4 个案例 + 编辑演示，单图渲染约 1–3 秒（stress 实测 1.4–2.7s/图）。
- 确定性：同一 spec 重复渲染，布局与几何一致（有环图固定 `seed=42`）；
  `tests/run_tests.py` 77 条断言可重复执行。
- 返工点被前移：`verify_sources` 在渲染前拦截缺来源；`validate_outputs` 在交付前
  拦截 SVG 文本缺失、DPI 不足、PNG/PDF 截断；`assemble_result` 消除手填 result.json。
- 编辑只需改 `spec.json` 的实体/关系，不需要重画：`edit_demo` 证明插入复合物后
  一键重绘，前后均 complete。

**缺何证据**

- **没有 A/B 计时/修改量统计**：未记录"基础 Agent 画一张图需要多少轮、人工改多少处"，
  也没有白板对照；效率增益只有定性描述。
- **没有多用户/多环境复现**：仅本机 Windows 一次环境；Harbor 未跑。
- **没有真实期刊退修场景**：未证明导出件能通过具体期刊的 PDF/EPS/TIFF 检查。

## 3. 创新增益（官方 15 分：新增能力 5 / 方法改进 5 / 创新证据 5）

**有何证据**

- 把"抽取→来源锚定→渲染→结构预检→脚本组装"串成可复跑管线；每个实体/关系强制
  绑定原文，`verify_sources` 同时检查 source 字符串与（可选）数字锚定。
- 导出前检查 PNG IEND、PDF %%EOF、SVG 可编辑文本数、provenance 覆盖率，能发现
  "文件存在但被截断"的假成功。
- 源码保持编辑：以 spec 为中心，插入/删除节点与关系后由同一渲染器重绘，
  `change_record.json` 记录 diff 与理由。
- 关系视觉语法固定（激活绿箭头、抑制红 T、结合灰线、磷酸化紫虚线、转运青点线），
  图例与关系类型一一对应。

**缺何证据**

- **没有与现成工具的对照**：未与 Graphviz、draw.io、BioRender、基础 Agent 的
  输出做同输入比较；"新增能力"只是相对本管线而言。
- **算法本身不新**：分层布局是拓扑排序，有环布局是 `networkx.spring_layout`；
  没有提出新的布局/抽取算法。
- **没有量化创新证据**：没有错误率、返工轮次、人工评分等指标；无法证明创新点
  的边界与价值。

## 4. 可靠体验（官方 10 分：调用 3 / 稳定 4 / 异常 3）

**有何证据**

- 异常路径全部真实跑过：非法 JSON → 四个脚本均退出 2、无 traceback；缺 `entities`
  → render 退出 2 且不产图；缺来源 → verify 退出 1、validate 退出 1、result=partial；
  截断 SVG/PNG/PDF → validate 退出 1、`all_pass=false` 且命中对应结构检查。
- 多任务：3 个案例顺序执行 + 同一 Python 进程 3 次 `render()`，case_id 与
  spec_sha256 各自绑定，无标题/哈希串扰（`multi_task_sequential` 13 条断言）。
- 压力：40 实体长图、8 实体 CJK 跨领域、3 次顺序、共享常量修改均通过
  （stress 10/10）。
- 失败模式表覆盖输入格式、缺字段、缺来源、字体、导出失败、partial 处置。

**缺何证据**

- **Harbor 未实跑**：容器路径、依赖、字体、权限均未知；这是最大的可靠性缺口。
- **平台工具未调用**：`font-discovery` / `pdf-render-tool` / `office-renderer`
  本地不存在，`renderer_available=false` 只是文档处置，未验证真实调用。
- **无字体环境未实测**：本地有 7 种 CJK 字体，未在"零 CJK 字体"容器验证方框行为。
- **长图版式未验证**：40 实体压力测试只断言"能渲染"，未检查重叠/可读性；
  分层布局在 40 层时节点框必然重叠。
- **并发/中断未测**：未测多进程同时写同一输出目录、进程被杀后的半成品。

## 5. 生态贡献（官方 10 分：文档 3 / 复用 4 / 分享 3）

**有何证据**

- 文档：`skill/SKILL.md`（用途、适用/不适用、8 步 Workflow、Validation、
  14 条 Failure modes、Hard constraints、Budget、synthetic 示例）；
  `references/interface.md`（CLI、退出码、字段、视觉语法）；
  `references/tool_adapters.md`（平台工具与缺失处置）；
  `references/environment.md`（版本、安装、路径、风险）。
- 复用：10 个脚本与 `Shared_Skills` 逐字节一致，可被其他题目直接复用；
  `tests/fixtures` + `tests/run_tests.py` 可作为回归题集；
  `works/` 提供 3 个生物通路夹具与 1 个负例。
- 可核验：`tests/shared_hashes.json` 固定打包脚本哈希；`works_manifest.json`
  记录每个产物的 SHA-256 与布局指标。

**缺何证据**

- **GitHub 公开链接未提供**：`GITHUB_URL.txt` 是占位符，无法获得 5 分附加分，
  也无法证明"匿名可打开"。
- **无许可证/贡献指南**：未写 LICENSE、CONTRIBUTING、issue 模板。
- **无模板库/配色预设/期刊导出预设**：只有代码内的关系配色，没有可分享的
  SVG 模板、图例规范文档或期刊参数预设。
- **无外部使用者反馈**：没有第三方按文档独立跑通的记录。

## 6. 结论（不打分）

本地能证明：**管线可运行、失败可识别、交付完整、来源可机械回溯、编辑可重绘**。
本地不能证明：**对官方隐藏案例的科学正确性、相对基础 Agent 的增益、Harbor 稳定性、
平台工具适配、GitHub 分享**。最需要补的三件事：Harbor 实跑、官方案例金标准对照、
有环图版式修复（画布内边距 ≥ 节点半宽）。
