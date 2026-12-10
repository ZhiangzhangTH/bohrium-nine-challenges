---
name: experimental-apparatus-route-figure
description: 把实验装置清单、方法段落或技术路线文本画成可编辑、可追溯的矢量图（SVG + PNG + PDF）。第一步逐条读 /input/case.json 的 output_contract，抠出确切文件名、JSON key 与字段语义；再用原文逐字锚定每个部件、端口与连接，运行 run_pipeline_v4.py 完成语义审计、布局修复、渲染、预检与契约组装。适用于 challenge-9034312d 的装置图、工艺流程图、物料流向图与技术路线图。
---

# 实验装置图与技术路线图（V4）

把「装置清单 / 方法段落 / 技术路线」变成别人能打开、能改、能复跑的矢量图。
合格标准是：**实体与端口可逐字回溯、箭头方向有原文依据、版面经坐标审计、契约字段真实填写**。
不适用：数据图表、生物机制图、PPT 排版。

## 第 0 步：读契约（不要跳过，这一步决定后面所有文件名）

打开 `/input/case.json`，逐条读 `output_contract`，把确切文件名、JSON key 及层级、字段语义、分辨率/画布/字体等硬约束写进 `/app/work/contract_notes.md`，并据此填写 `spec.contract_values`。契约里没有的键不要臆造，契约里有的键一个不能少；契约与题面冲突时以 `case.json` 为准并在 `verification` 记录。

## Workflow

1. **读真实材料**：正文或 PDF（文本抽取失败用 OCR，仍失败则 `blocked`）。原文逐字写入 `/app/work/source_material.txt`，不得以领域常识补写材料。
2. **建覆盖清单**：先写 `source_inventory`（每个必需实体/连接/步骤一条，含连续原文 `source`），再写 `used_source_ids`。只画材料点名的部件、步骤与接口；`label` 保持原文拼写与编号。
3. **抽实体与端口**：`entities[]` 为 `{id, kind: component|step|milestone, label, source}`。原文明确写出入口/出口时才声明 `ports[]:{id, direction: in|out|bidirectional, side, source}`；没有端口依据就不声明，不得凭装置常识补口。
4. **抽关系**：`relationships[]` 为 `{from, to, type: flows_to|leads_to|next_step, source, medium, role, from_port, to_port}`。方向只能来自原文的出口/入口、先后、分流合流措辞；`role=recycle` 必须同时满足“原文有回流/返回线索”且“图中确实闭环”。两端端口要成对且方向相容。
5. **运行单入口管线**：
   ```bash
   python /skills/weekly-skill/scripts/run_pipeline_v4.py /app/work/spec.json \
       /app/work/source_material.txt /app/output --contract /input/case.json --strict-numbers
   ```
   顺序固定为 `ch04_checks`（覆盖/接口/方向/步骤链）→ `layout_audit`（节点框边界与重叠修复）→ `render_schematic`（SVG/PNG/PDF）→ `validate_outputs`（真实文件预检）→ `result_contract`（契约组装）。语义审计失败时不渲染；布局不合规时不得 `complete`。
6. **定向修复再重跑**：按 `source_check.json` 的错误类型修改 spec（补漏项、改方向、删无据连接、修步骤链），不要改材料迁就图。`layout_audit.json` 给出初始与修复后的矩形坐标、迭代次数，若修复后仍失败就扩大画布或拆分子图。
7. **核对结果**：`result.json` 由脚本生成，`case_id` 复制输入，全部契约字段镜像到根部，`files` 记录真实字节数；不确定与缺失写入 `missing_information`/`limits`，状态由检查结果决定，不由推测决定。

## Validation（写完自查，8 项全过才允许 `status=complete`）

| # | 检查 | 判据 | 不过怎么办 |
|---|---|---|---|
| 1 | 契约字段齐备 | 每个 `output_contract` 键有非空实际值并镜像到结果根部 | 补值；补不出则 `partial` 并写 `missing_information` |
| 2 | 来源覆盖无遗漏 | `source_inventory` 每项可逐字定位，`used_source_ids` 覆盖全部必需项 | 补画漏项或调整清单；不得只画“记得的部分” |
| 3 | 接口与方向成立 | 端口成对、方向相容；每条连接的方向证据是连续原文 | 改端口/方向或删除该连接，并记录缺失信息 |
| 4 | 回流与步骤链自洽 | 回流有原文线索且闭环；编号步骤按原文顺序形成连续链 | 修图或修 role；步骤名中的“循环”不等于回流边 |
| 5 | 版面无重叠/出界 | `layout_audit.all_pass=true`，节点框互不重叠且位于安全画布内 | 重排、加宽画布或拆子图，禁止带重叠交付 |
| 6 | 矢量与导出合规 | SVG 为可编辑 `<text>` 且无内嵌位图；PNG 达 DPI；PDF 结构完整 | 重导；不得用截图冒充矢量 |
| 7 | 预检真实通过 | `preflight.all_pass=true`，含语义与布局两类检查 | 按失败项修复后重跑 |
| 8 | 状态自洽 | 仅 1–7 全过才 `complete`，否则 `partial/blocked` + `limits` | 不要用解析成功冒充案例完成 |

## Failure modes

| 症状 | 原因 | 动作 |
|---|---|---|
| 契约文件名/键错误 | 按习惯命名而没照抄 | 回第 0 步逐字符核对 |
| 只覆盖部分材料 | 先画图后补来源 | 先建 `source_inventory`，由漏项驱动补图 |
| 箭头反向 | 误读“A 出口接 B 进料口” | 逐条对照原文，必要时声明端口方向 |
| 假回流 | 看到“循环”二字就画回边 | 要求原文回流线索与图中闭环同时成立 |
| 节点重叠/出界 | 按画布等分而忽略框宽 | 用布局审计修复并保留坐标证据 |
| 中文方框 | 字体缺失 | 用 CJK 回退链重导，仍失败则在 `limits` 说明 |
| 位图冒充矢量 | SVG 内嵌 PNG | 全部用矢量图元重绘 |
| 材料无法读取 | 扫描件无文本层 | OCR；失败则 `blocked` + 原因 |

## Hard constraints

- 不补：正文没有的部件、端口与连接一律不画。
- 不改写：标签与编号逐字照抄原文。
- 不反向：方向必须有原文依据，方向不明就撤边并记录。
- 不冒充：`complete` 只来自全部检查通过；预检失败、来源缺失或布局失败时如实降级。
- 不交位图：SVG 文字必须为 `<text>`。
- 不塞私货：输出目录只放本案例真实结果与证据，不放示例、本地测试脚本或日志。

## Budget（预算）

单次执行 900 秒 / 64 次模型请求 / 单响应 16384 token。读材料与建覆盖清单优先；脚本渲染与审计为秒级，剩余预算用于漏项与方向复核。实体超过 25 个时先拆子图，不硬塞一张画布。先产出可核验的部分结果，再做一次定向修复与最终机械检查。

## 交付清单

`/app/output/`：`figure.svg`、`figure.png`、`figure.pdf`、`provenance.json`、`layout_audit.json`、`source_check.json`、`preflight.json`、`result.json`，以及契约额外要求的文件。每个文件都必须由本次运行真实生成。

## 本地验证记录

- V4 12/12 检查通过：装置、六步路线、回流三个正例；方向、端口、假回流、无环回流、断链、漏项负例；布局重叠单元检测；环上主流边无误报。
- 这些是本地材料案例，不是组织方固定案例，不代表平台得分。
