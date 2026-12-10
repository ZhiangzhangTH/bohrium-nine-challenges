---
name: scientific-schematic-renderer
description: 从科研材料（论文段落、实验记录、技术路线）抽取实体—关系结构，用确定性脚本生成可编辑 SVG 科研示意图并导出 PNG/PDF，附带来源锚定 source_check.json、机械预检 preflight.json 与脚本组装的 result.json。适用于机制图、通路图、流程图、技术路线图等要求可复跑、可溯源、可编辑的绘制任务；不适用于统计图数值计算、海报版式或艺术插画。
---

# 科研示意图生成与编辑（Scientific Schematic Renderer，V4）

V4 主路径使用单入口 `run_schematic_v4.py`，新增 `source_inventory/used_source_ids` 覆盖检查、关系类型文字依据、图例词表一致性、节点框布局审计和箭头边界截断。语义检查失败不渲染，布局失败不 `complete`：

```bash
python /skills/weekly-skill/scripts/run_schematic_v4.py /app/work/spec.json \
    /app/work/source_material.txt /app/output --contract /input/case.json \
    --profile generic --strict-numbers
```

每个必需实体/关系先登记为 `source_inventory` 项，再用 `used_source_ids` 标明实际采用；`semantic_policy.type_cues="required"` 时，激活/抑制/结合/修饰等关系必须在 `source` 中找到对应措辞。`layout_audit.json` 记录初始与修复后的真实矩形坐标。旧四步接口保留用于回归，但正式 V4 运行不再使用它。

本 Skill 把 `/input/case.json` + `task.md` 中的科研材料转成**可编辑的实体—关系示意图**：
先抽取实体与有向关系并逐条绑定原文出处，再用确定性渲染器输出 SVG（真实可编辑
`<text>` 与矢量图元）、PNG、PDF，最后用独立校验器检查真实产物并由脚本组装
`/app/output/result.json`。科学内容只来自输入材料，**不用生图模型补全机制**。

适用：机制图 / 信号通路 / 实验流程 / 技术路线 / 结构关系图。
不适用：统计图表的数值计算与统计方法选择、海报封面版式、艺术插画、论文正文写作。

## Workflow

以下步骤与官方运行契约一致：输入 `/input/case.json` 与 `task.md`，中间件写
`/app/work`，最终交付写 `/app/output`（含 `result.json`）。任一步失败先停下排查，
不要把失败状态写成成功。

1. **读取真实输入（不猜内容）**
   - 读取 `/input/case.json` 与 `/input/task.md`；按 `case.json.materials` 的记录打开真实材料
     文件（文本 / PDF / 表格）。PDF 用 `pdf-text-tool` 或 `scripts/extract_pdf.py` 抽取正文，
     不依赖文件名或领域标签推断内容。
   - 记录输入清单与每个文件的 SHA-256、页数/行数；把材料原文另存为
     `/app/work/source_material.txt`（供第 3 步逐字回查）。
   - 从 `case.json` **原样复制** `case_id` 与 `output_contract` 到 `spec.json`。
     官方 `output_contract` 的具体字段未公开：case.json 里有什么键就复制什么键，
     不新增、不改名、不臆造字段。

2. **探测运行环境（字体与平台工具）**
   - 查看 `environment/resources.yaml`（平台提供）。若存在 `font-discovery` 工具，先查询可用
     CJK 字体（如 Noto Sans CJK SC / Source Han Sans SC / SimHei），把结果写入
     `/app/work/env_probe.json` 的 `cjk_fonts`；脚本 `fig_common.configure_matplotlib()` 已按
     Microsoft YaHei → SimHei → Noto Sans CJK SC → Noto Sans SC → Source Han Sans SC →
     Arial Unicode MS → DejaVu Sans 的顺序选择，无需改代码。
   - 若存在 `office-renderer` / `pdf-render-tool`，用它们为最终 PDF/PNG 生成预览并记录
     `renderer_available=true` 与工具名；**本地或容器没有这些工具时，必须在运行记录
     （`/app/work/env_probe.json` 或 `render_note.json`）中如实写 `renderer_available=false`，
     不得声称已用平台工具渲染**。此时 `figure.svg` / `figure.png` / `figure.pdf` 仍是
     渲染器真实产物，可直接人工检查。

3. **抽取实体与关系 → `spec.json` + `source_material.txt`**
   - `entities[]`：`id`（唯一、稳定）、`label`（图面文字）、`kind`
     （gene/protein/complex/cell/compartment/component/sample/step/milestone/default）、
     `source`（材料原文片段，禁止空或 `UNSPECIFIED`）。
   - `relationships[]`：`from` / `to`（必须是已存在的实体 id）、`type`
     （activates / inhibits / phosphorylates / binds / transports / translocates /
     produces / converts_to / promotes / leads_to / blocks / …）、`source`。
     **方向必须由原文陈述决定**：原文说 A 抑制 B 就画 A ⊣ B；不得把抑制画成激活、
     不得反转上下游、不得把包含关系画成并列。
   - 只保留材料明确出现的实体与明确陈述的关系；材料没给的基因名、浓度、时间点、
     单位、数值一律不补。定量示意图（panels）中的每个数字都必须能在材料原文中找到。
   - `legend`：为每个实际使用的 `type` 给出中文图例文字；图例项与关系类型一一对应。
   - 可选字段：`title`、`export`（`width_in`/`height_in`/`dpi`）、`n_entities`、
     `n_relationships`。`export.dpi` 默认 300。

4. **来源锚定：`verify_sources.py`**
   ```bash
   python /skills/weekly-skill/scripts/verify_sources.py \
       /app/work/spec.json /app/work/source_material.txt /app/work
   ```
   - 退出码 0 且 `source_check.json.all_anchored == true` 才继续。
   - 脚本会逐个检查 entities / relationships / panels / slides 的 `source`：非空、非
     `UNSPECIFIED`，且（给了材料文件时）source 字符串能在材料原文中找到。
   - 定量 case 追加 `--strict-numbers`：panels 的 `points` 中每个数字都必须出现在材料中，
     否则退出 1。默认只报告不拦截，SKILL.md 建议定量图一律加严格模式。
   - 该检查只是**机械锚定**，不认证科学正确性；科学判断仍需按第 3 步逐条核对原文。

5. **渲染：`render_schematic.py`**
   ```bash
   python /skills/weekly-skill/scripts/render_schematic.py /app/work/spec.json /app/output
   ```
   产出 `figure.svg`（`svg.fonttype=none`，文字是可编辑 `<text>`）、`figure.png`
   （按 `export.dpi`）、`figure.pdf`、`provenance.json`（含 `case_id`、`spec_sha256`、
   每个实体/关系的 source）。无环图用分层布局；有环图（负反馈）用固定
   `seed=42` 的 spring 布局，避免退化成单列。

6. **机械预检：`validate_outputs.py`**
   ```bash
   python /skills/weekly-skill/scripts/validate_outputs.py \
       /app/work/spec.json /app/output --kind figure \
       --preflight /app/output/preflight.json
   ```
   检查真实文件：SVG/PNG/PDF/provenance 存在且非空；SVG 可编辑 `<text>` 数 ≥
   实体数 + 标题 + 关系类型数；PNG 实际 DPI ≥ 请求值且结构完整（IEND）；PDF 结构完整
   （`%%EOF`）；provenance 覆盖全部实体/关系且无 `UNSPECIFIED`。退出码 0 且
   `preflight.json.all_pass == true` 才继续。

7. **组装结果：`assemble_result.py`**
   ```bash
   cp /app/work/source_check.json /app/output/source_check.json
   python /skills/weekly-skill/scripts/assemble_result.py /app/work/spec.json /app/output
   ```
   `result.json` 必须由脚本生成，禁止手填。脚本读取**实际**的 `preflight.json` 与
   `source_check.json`，输出 `case_id`、`status`（complete/partial）、`all_pass`、
   `all_anchored`、`files`、`counts`、`verification`、`source_anchoring`、
   `output_contract`；partial 时附 `limits`。只有 `all_pass && all_anchored` 才是
   `complete`。

8. **交付前自检**
   - `result.json` 含 `case_id`、`status`、`files`、`counts`、`verification`、
     `source_anchoring`，且 `output_contract` 与 `/input/case.json` 一致。
   - `files` 列出的每个文件都在 `/app/output` 存在且非空；SVG 用文本编辑器能改字；
     PNG 用图像查看器能打开；PDF 用阅读器能打开。
   - 失败/缺失/不确定分别写清楚：`status=partial`、`limits`、哪些来源未能锚定、
     哪个导出未通过；不得把 partial 说成 complete。

## Validation

机械检查（脚本，可复跑）：

1. `verify_sources.py` 退出 0；`source_check.json.all_anchored == true`，
   `n_problems == 0`；定量 case 还要求 `numbers_all_anchored == true`。
2. `render_schematic.py` 退出 0；`figure.svg` / `figure.png` / `figure.pdf` /
   `provenance.json` 四件都存在且非空。
3. `validate_outputs.py --kind figure` 退出 0；`preflight.json.all_pass == true`。
4. `provenance.json.spec_sha256` 等于按规范 JSON（`sort_keys=True`、`ensure_ascii=False`）
   重算的 spec 哈希；`provenance.entities/relationships` 数量与 spec 一致。
5. `result.json.status == "complete"`；`files` 覆盖 6 个由脚本产出的文件
   （`figure.svg`/`figure.png`/`figure.pdf`/`provenance.json`/`preflight.json`/
   `source_check.json`），`result.json` 自身在同目录但不回列进 `files`。

人工/科学复核（脚本不能代替）：

6. 逐条把 `entities[].label`、`relationships[].from/to/type` 与 `source` 指回的原文对照：
   方向、抑制/激活、上下游、包含关系是否正确。
7. 图例覆盖所有关系类型，颜色/线型/端点与语义一致（绿箭头=激活/促进，红 T 形=抑制，
   灰线=结合，紫虚线=磷酸化/修饰，青点线=转运）。
8. 布局可读性：节点不重叠、文字不出框、引导线不穿越无关节点；有环图不得退化为单列。
9. 导出可编辑性：SVG 中每个标签都是 `<text>`（不是路径轮廓）；PNG DPI 与
   `export.dpi` 一致；PDF 可打开。

已知限制（必须如实告知用户）：

- 下列两项是**旧四步 V3 入口**的已知缺陷：有环图边缘节点可能裁切，固定 0.34 in 截断可能遮住箭头。V4 单入口已分别用 `layout_audit.json` 的节点框审计和射线—矩形截断处理；只有实际审计通过才能声明布局合规。
- 极端高密度图若修复后仍重叠/越界，应扩大画布或拆子图，不能靠缩小到不可读来通过检查。
- 字体：matplotlib 不做逐字回退。若环境没有任何 CJK 字体，SVG 仍是可编辑 Unicode
  文本，但 PNG/PDF 中的中文会显示为方框；此时用 `font-discovery` 查字体或安装
  Noto Sans CJK SC 后重跑。

## Failure modes

| 症状 | 动作 |
| --- | --- |
| 输入 JSON 格式错误：脚本 stderr `ERROR: invalid input: Expecting value ...`，退出码 **2**，无 traceback | 用 `python -m json.tool spec.json` 定位行列；修正引号/逗号/编码（UTF-8，可带 BOM），不要改脚本 |
| 缺字段：`spec.entities is empty` / `entity without 'id' field` / `duplicate entity id` / `relationship references unknown entity id`，render 退出码 **2** | 按报错补 `entities`、唯一 `id`、修正 `from`/`to` 指向已存在实体后重跑 |
| `verify_sources` 退出 1，problem=`missing/UNSPECIFIED source` | 为对应实体/关系补一个**原文中真实存在**的 source 片段；找不到依据就删除该实体/关系，不要编造 |
| `verify_sources` 退出 1，problem=`source not found in material` | source 与 `source_material.txt` 不一致（空格/标点/转写差异）；改成原文的连续片段，或把原文正确写入材料文件 |
| `--strict-numbers` 退出 1，`numbers_unanchored` 非空 | 数字未在材料中出现；删除该数字或补上材料原文；不得保留无法回溯的浓度/时间点/单位 |
| `preflight` 的 `no UNSPECIFIED entity source` 失败 | 实体 source 仍是 `UNSPECIFIED`；补齐后重跑 verify → render → validate → assemble（validate 只查实体，关系级靠 verify_sources） |
| `preflight` 的 `SVG has editable <text>` 数量不足 | 标签/标题/图例缺失或渲染中断；检查 spec 的 `title`、`legend` 与实体 label，重跑 render |
| `preflight` 的 `PNG structurally complete (IEND)` 或 `PDF structurally complete (%%EOF)` 失败 | 导出被截断/磁盘写满/进程被杀；重跑 render，确认文件大小非零；仍失败则检查 matplotlib 后端与磁盘权限 |
| PNG DPI 低于请求值 / `unreadable` | `export.dpi` 与保存参数不一致或 PNG 损坏；重跑 render，并用 `fc.png_info` 复核实际 DPI |
| 中文显示为方框或 stderr 出现 `Glyph ... missing from current font` | 运行 `font-discovery` 查可用 CJK 字体；安装 Noto Sans CJK SC / Source Han Sans SC 后重跑；SVG 文本本身仍是可编辑 Unicode |
| 有环图所有节点同一 x（单列） | 确认 `networkx` 已安装（spring 布局依赖）；本包 `fig_common.positions()` 对环使用 `seed=42`；若仍单列，检查是否误用了旧版脚本 |
| 平台工具不可用（`office-renderer` / `pdf-render-tool` 不存在） | 在 `env_probe.json` / `result.json` 记 `renderer_available=false`，用 PNG/PDF 直接人工检查；**不得声称已用平台工具渲染** |
| `result.json.status=partial` 但本应完整 | 读 `verification` 找失败项、读 `source_anchoring.problems` 找未锚定来源；修复后按 4→7 顺序重跑，不要手改 result.json |
| 输出目录已有旧文件 | 先清空本次要覆盖的 7 个交付物再渲染，避免把上一案例的产物混入本案例 |

## Hard constraints

- **不编造**：材料中未出现的实体、未陈述的关系、未给出的方向/数值/单位，一律不得添加；
  不用"领域常识"补全机制。
- **不把位图塞进 SVG 冒充矢量**：SVG 必须是真实 `<text>` 与矢量图元；文字保持可编辑。
- **确定性**：同一 spec 生成相同布局与几何；有环图固定 `seed=42`；除时间戳外不引入随机。
- **可追溯**：每个实体和关系都有 source，且 source 能在材料原文中逐字找到；
  `provenance.json` 必须含 `spec_sha256`。
- **result.json 只能由 `assemble_result.py` 生成**，禁止手填或事后改 `status`。
- **不提交预制答案**：本 Skill 不包含正式案例的图稿或结果；`examples/` 中的内容是
  合成的接口示例，明确标注 non-formal。
- **不虚构平台状态**：未运行的渲染工具、未取得的分数、未验证的隐藏案例，都写"未验证"。
- **包体约束**：≤50 个 UTF-8 文本文件、单文件 ≤500KB、合计 ≤2MB、无 symlink。
- **预算内运行**：不发起与绘图无关的网络请求；超预算即停止并交付已完成的 partial。

## Budget

单次运行预算：**64 次模型请求 / 900 秒 / 单次响应 16384 token（含推理）**。
超预算时优先保证：`spec.json` + `source_material.txt` + `figure.svg` 已落盘，
再补 PNG/PDF 与 `result.json`；不得用追加远程调用绕过预算。

## 最小调用示例

> **示例（synthetic，非正式案例结果）**：以下 spec 与输出是为说明接口而手写的合成数据，
> 不是任何官方案例的答案，也不代表正式评分结果。

`/app/work/spec.json`（合成，2 个实体、1 条关系）：

```json
{
  "case_id": "synthetic-demo",
  "title": "合成示例：A 激活 B",
  "entities": [
    {"id": "a", "label": "蛋白 A", "kind": "protein", "source": "蛋白 A 激活蛋白 B"},
    {"id": "b", "label": "蛋白 B", "kind": "protein", "source": "蛋白 A 激活蛋白 B"}
  ],
  "relationships": [
    {"from": "a", "to": "b", "type": "activates", "source": "蛋白 A 激活蛋白 B"}
  ],
  "export": {"width_in": 6.0, "height_in": 3.0, "dpi": 300},
  "legend": {"activates": "激活"},
  "output_contract": {"kind": "figure", "editable_svg": true}
}
```

`/app/work/source_material.txt`：`蛋白 A 激活蛋白 B`

调用：

```bash
python /skills/weekly-skill/scripts/verify_sources.py /app/work/spec.json /app/work/source_material.txt /app/work
python /skills/weekly-skill/scripts/render_schematic.py /app/work/spec.json /app/output
python /skills/weekly-skill/scripts/validate_outputs.py /app/work/spec.json /app/output --kind figure --preflight /app/output/preflight.json
cp /app/work/source_check.json /app/output/source_check.json
python /skills/weekly-skill/scripts/assemble_result.py /app/work/spec.json /app/output
```

示意输出（节选，合成示例）：

```json
{
  "case_id": "synthetic-demo",
  "status": "complete",
  "all_pass": true,
  "all_anchored": true,
  "files": {"figure.svg": "figure.svg", "figure.png": "figure.png",
            "figure.pdf": "figure.pdf", "provenance.json": "provenance.json",
            "preflight.json": "preflight.json", "source_check.json": "source_check.json"},
  "counts": {"n_entities": 2, "n_relationships": 1}
}
```

完整字段与失败路径见 `references/interface.md`；平台工具适配见
`references/tool_adapters.md`。

## 本地 V4 验证

原回归 9/9 通过；V4 6/6 通过（自噬正例、13 个锚定项、关系类型/图例/覆盖负例、宽节点截断单测）。`works_v4/autophagy_v4` 是本地材料案例，不是组织方固定案例，不代表平台得分。
