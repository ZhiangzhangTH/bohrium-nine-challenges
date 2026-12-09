# 接口与数据契约（Scientific Schematic Renderer）

本文件是 `SKILL.md` 的补充说明，描述脚本的真实命令行、退出码、`spec.json` 字段与
`result.json` 结构。所有命令均在 Linux 容器（Harbor）与本地 Windows + Python 3.11
上实测；路径示例按官方运行期目录。

## 1. 路径约定

| 角色 | 官方路径 | 说明 |
| --- | --- | --- |
| 输入 | `/input/case.json`、`/input/task.md` | 只读；材料按 `case.json.materials` 指向的真实文件读取 |
| 中间件 | `/app/work/spec.json`、`/app/work/source_material.txt`、`/app/work/source_check.json` | 可写；`source_check.json` 也可复制到输出目录 |
| 最终交付 | `/app/output/` | `figure.svg`、`figure.png`、`figure.pdf`、`provenance.json`、`preflight.json`、`source_check.json`、`result.json` |
| Skill 安装 | `/skills/weekly-skill/` | 评测器安装位置；脚本在 `/skills/weekly-skill/scripts/` |

若运行环境把 Skill 放在别处，用 `SKILL_DIR` 指代其根目录即可，其余不变。

## 2. 脚本与退出码

### verify_sources.py

```
verify_sources.py <spec.json> <source_material.txt> <outdir> [--strict-numbers]
```

| 退出码 | 含义 |
| --- | --- |
| 0 | 所有 source 非空且可在材料中找到（严格模式下数字也全部锚定） |
| 1 | 存在 `missing/UNSPECIFIED source`、`source not found in material`，或严格模式下数字未锚定 |
| 2 | 输入无法解析（JSON 损坏、编码错误、文件不存在） |

输出 `<outdir>/source_check.json`：`case_id`、`n_checked`、`n_problems`、
`all_anchored`、`problems[]`、`n_numbers`、`numbers_all_anchored`、
`numbers_unanchored[]`、`strict_numbers`、`note`。
`all_anchored=true` 只表示机械锚定通过，**不认证科学正确性**。

### render_schematic.py

```
render_schematic.py <spec.json> <outdir>
```

| 退出码 | 含义 |
| --- | --- |
| 0 | 产出 `figure.svg`、`figure.png`、`figure.pdf`、`provenance.json` |
| 2 | spec 结构错误：`entities` 为空、实体缺 `id`、`id` 重复、关系引用未知实体、JSON 无法解析 |

`provenance.json` 含 `case_id`、`title`、`generated_at`、`spec_sha256`、
`entities[]`（id/label/source）、`relationships[]`（from/to/type/source）、
`renderer`。

### validate_outputs.py

```
validate_outputs.py <spec.json> <outdir> [--kind figure|chart|abstract|pptx] [--preflight PATH]
```

对 figure 逐项检查：四件产物存在；SVG `<text>` 数 ≥ 实体数 + 标题 + 关系类型数；
PNG 实际 DPI ≥ `export.dpi`；PNG 结构完整（IEND）；PDF 结构完整（`%%EOF`）；
provenance 覆盖全部实体/关系；无 `UNSPECIFIED` 实体 source。

| 退出码 | 含义 |
| --- | --- |
| 0 | `all_pass=true` |
| 1 | 至少一项检查失败（`all_pass=false`，`checks[]` 给出 required/measured） |
| 2 | spec 无法解析 |

### assemble_result.py

```
assemble_result.py <spec.json> <outdir> [--contract contract.json]
```

读取**实际**的 `preflight.json` 与 `source_check.json`，写 `result.json`：

| 字段 | 来源/含义 |
| --- | --- |
| `case_id` | spec（原样来自 `/input/case.json`） |
| `status` | `complete` 仅当 `all_pass && all_anchored`，否则 `partial` |
| `all_pass` / `all_anchored` | 两个检查文件的汇总 |
| `files` | 输出目录中真实存在的交付文件（文件名 → 文件名） |
| `counts` | `n_entities` / `n_relationships`（来自 preflight 或 spec），可选 `n_panels` / `n_slides` |
| `verification` | `preflight.json.checks` 原样透传 |
| `source_anchoring` | `source_check.json` 原样透传 |
| `output_contract` | 从 spec（即 `/input/case.json`）原样透传，不改键名 |
| `limits` | 仅 partial 时出现，说明哪一项未通过 |

退出码：0 成功；2 输入无法解析。**禁止手写或后改 `result.json`。**

## 3. spec.json 字段

```json
{
  "case_id": "string，原样来自 case.json",
  "title": "图标题（可选）",
  "n_entities": 0,
  "n_relationships": 0,
  "entities": [
    {"id": "唯一 id", "label": "图面文字", "kind": "protein", "source": "材料原文片段"}
  ],
  "relationships": [
    {"from": "实体 id", "to": "实体 id", "type": "activates", "source": "材料原文片段"}
  ],
  "export": {"width_in": 7.0, "height_in": 4.5, "dpi": 300},
  "legend": {"activates": "激活"},
  "output_contract": {"…": "从 case.json 原样复制"}
}
```

约束：

- `id` 唯一、非空，建议用稳定的英文/缩写 id；`label` 是唯一会画到图上的文字。
- `from` / `to` 必须引用已存在实体；方向由原文决定。
- `source` 必须是 `source_material.txt` 中的连续片段（忽略空白后比较）；
  不得写 `UNSPECIFIED`，不得写材料中没有的句子。
- `kind` 决定配色：gene 蓝、protein 绿、complex 橙、cell 紫、compartment 灰、
  component 青、sample 粉、step 灰、milestone 黄。
- `legend` 必须覆盖所有实际使用的 `type`；缺项时图例会回退显示英文 type。

## 4. 关系视觉语法

| type 组 | 颜色 | 线型 | 端点 | 语义 |
| --- | --- | --- | --- | --- |
| activates / promotes / increases / upregulates | 绿 `#2e7d32` | 实线 | 箭头 | 激活/促进 |
| inhibits / suppresses / decreases / downregulates / blocks | 红 `#c62828` | 实线 | T 形 | 抑制/阻断 |
| binds / interacts / associates | 灰 `#455a64` | 实线 | 无 | 结合/相互作用 |
| modifies / phosphorylates / regulates | 紫 `#6b1b9a` | 虚线 | 箭头 | 修饰/磷酸化/调控 |
| transports / translocates | 青 `#00695c` | 点线 | 箭头 | 转运/转位 |
| produces / converts_to / leads_to / flows_to | 深灰 `#37474f` | 实线 | 箭头 | 生成/转化/流向 |

未列出的 type 使用灰 `#444444` 实线箭头，并在图例中显示原始 type 字符串。
若语义不是激活，**不要**为了好看改成 activates。

## 5. 与官方 output_contract 的关系

官方 `output_contract` 的具体字段与校验方式未公开（`challenge.json` 的
`scoring.contract_status` 为 `unknown`）。本 Skill 的处理原则：

1. 从 `/input/case.json` 原样复制 `output_contract` 到 `spec.json`，再透传到
   `result.json`；
2. 不假设字段名、不新增"看起来合理"的键；
3. 若 case.json 没有 `output_contract`，`result.json` 就不写该键，并在
   `limits`/运行记录中说明"契约未提供"。

`files` 中列出的 6 个文件是脚本实际产出的文件；`result.json` 自身由
`assemble_result.py` 写在同目录，不回列进 `files`。
