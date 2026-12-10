---
name: graphical-abstract
description: 把研究材料压缩成单页图形摘要（问题→方法→结果→结论）：从材料抽取 panel spec，逐 panel 做来源锚定与数字锚定回查，用确定性版式渲染可编辑 SVG 与 PNG/PDF，并由预检与装配脚本产出 preflight.json / provenance.json / result.json。结构化版式，非 AI 生图。
---

# Graphical Abstract（图形摘要，V4）

V4 主路径使用 `run_abstract_v4.py`，先检查四要素、阅读顺序、覆盖清单与数字，再渲染并用 Matplotlib 真实字体边界框检查每个文本块；溢出时按 0.5 pt 步长缩小，低于 6 pt 仍溢出则失败。`points>4` 不再允许“截断但完成”，必须精简或拆图。

```bash
python /skills/weekly-skill/scripts/run_abstract_v4.py /app/work/spec.json \
    /app/work/source_material.txt /app/output --contract /input/case.json --strict-numbers
```

新增交付 `text_fit.json`，记录每个角色、标题、要点的初始/最终字号、文本边界、panel 边界和溢出量。`source_inventory` 每项必须是材料中的连续原文，`used_source_ids` 覆盖全部必需项。旧四步接口仅用于兼容回归。

赛题：`graphical-abstract-7030fff2`（CH05）。本 Skill 在**单页**内组织「研究问题 → 方法 → 核心结果 → 结论」，保证：

- 图面实体/阶段与来源材料逐条对应（`source` 必须能在材料中逐字找到）；
- 图中数字能在材料中找到（`--strict-numbers` 时是硬闸门）；
- 同一 spec 稳定复现同一版式（确定性布局，不调用生图模型）；
- 交付**可编辑 SVG**（`svg.fonttype="none"`，文字是 `<text>`）与 PNG/PDF 导出件；
- 每个 panel 的来源、预览、导出检查、运行状态都有 JSON 记录，可独立复核。

> 设计取舍（如实声明）：本 Skill 用**结构化 panel 版式**而不是 AI 生图。优点是确定性、可编辑、可回查；代价是美观度与图形隐喻弱于生图模型。图面是「卡片 + 箭头」的科研摘要版式，不是机制插画。

## Workflow

安装位置约定：Skill 根目录记为 `$SKILL_DIR`（官方安装后为 `/skills/weekly-skill`，提交入口为 `/app/submission/SKILL.md`）；脚本在 `$SKILL_DIR/scripts/`。**若 shell 未定义该变量，请直接用 `SKILL.md` 所在目录的绝对路径替换**（即运行 `python /skills/weekly-skill/scripts/render_abstract.py ...`）。运行期输入 `/input/case.json` + `task.md`，工作目录 `/app/work`，产物写 `/app/output`。

严格按以下四步执行，**任一步失败先修复再继续**：

1. **`verify_sources` — 抽取并回查来源/数字**
   - 读 `/input/case.json`、`task.md` 与题面提供的材料（PDF/文本/实验记录）。把材料原文（不改写、不演绎）保存为 `/app/work/source_material.txt`。
   - 把「问题 / 方法 / 结果 / 结论」抽取为 `panels`，每个 panel 含 `id`、`role`、`title`、`points`（2–4 条）、`source`。`source` 必须是材料中逐字出现的锚点（如 `[S4 结果]` 或 `研究描述·结果段`）。
   - 写 `spec.json`（schema 见下），然后运行：
     ```bash
     python "$SKILL_DIR/scripts/verify_sources.py" /app/work/spec.json \
         /app/work/source_material.txt /app/output --strict-numbers
     ```
   - 产出 `source_check.json`：`all_anchored`（来源串是否都在材料中）、`numbers_all_anchored`（points 中的数字是否都在材料中）。rc=0 才继续；rc=1 表示有未锚定项，回到上一步改 spec 或材料定位。
2. **`render_abstract` — 确定性渲染**
   ```bash
   python "$SKILL_DIR/scripts/render_abstract.py" /app/work/spec.json /app/output
   ```
   产出 `figure.svg` / `figure.png` / `figure.pdf` / `provenance.json`（逐 panel 的 `role/title/source/points_total/points_rendered/truncated`、`layout`、`spec_sha256`）。
3. **`validate_outputs` — 读真实文件的机械预检**
   ```bash
   python "$SKILL_DIR/scripts/validate_outputs.py" /app/work/spec.json /app/output \
       --kind abstract --preflight /app/output/preflight.json
   ```
   检查：4 个文件存在；SVG `<text>` 数 ≥ `2×panels + 标题`；四要素齐全；PNG DPI ≥ 请求值；PNG 结构完整（签名/块长度/IEND）；PDF 结构完整（`%PDF` + `%%EOF`）；`points>4` 的截断必须在 provenance 中登记。rc=0 才 `all_pass=true`。
4. **`assemble_result` — 机械装配 result.json**
   ```bash
   python "$SKILL_DIR/scripts/assemble_result.py" /app/work/spec.json /app/output \
       --contract /input/case.json
   ```
   `status` 由 `preflight.all_pass` **且** `source_check.all_anchored` 决定（`complete` / `partial`）；`counts.n_panels`、`roles`、`layout`、`truncated_panels`、`verification`、`source_anchoring` 均来自真实文件；`output_contract` 从 `--contract` 透传。**不要手写 result.json。**

### spec.json schema

```json
{
  "case_id": "从 /input/case.json 复制",
  "title": "一句话图标题",
  "export": {"width_in": 8.5, "height_in": 5.0, "dpi": 300},
  "layout": {"cols": 4},
  "panels": [
    {"id": "Q1", "role": "问题", "title": "科学问题",
     "points": ["要点 1", "要点 2"], "source": "材料中逐字出现的锚点"},
    {"id": "M1", "role": "方法", "title": "方案", "points": ["…"], "source": "…"},
    {"id": "R1", "role": "结果", "title": "主要发现", "points": ["…"], "source": "…"},
    {"id": "C1", "role": "结论", "title": "结论", "points": ["…"], "source": "…"}
  ]
}
```

- `panels` 数组顺序 = 阅读顺序；渲染器不重排。
- `layout.cols` 可选：默认 `min(n, 4)`；`{"cols": 1}` 得到单栏竖排。跨行连接用直角折线（elbow），不穿板。
- `role` 必须覆盖四要素（中英文别名均可：问题/背景/背景与问题、方法、结果/量化、结论/展望）。缺少任一角色时 `validate_outputs` rc=1。
- `export` 决定画布英寸与 DPI；PNG 的 `pHYs` 必须 ≥ 请求 DPI。

### 最小调用示例（示例（synthetic），非正式案例结果）

以下 4-panel 输入是**为说明接口而编的最小示例**，数值为占位值，输出仅作接口示意，**不是**官方固定案例的答案：

```bash
mkdir -p /tmp/ga_demo && cd /tmp/ga_demo
cat > spec.json <<'JSON'
{
  "case_id": "demo_synthetic",
  "title": "示例：A 处理提升 B 稳定性（synthetic）",
  "export": {"width_in": 8.5, "height_in": 5.0, "dpi": 300},
  "panels": [
    {"id": "Q1", "role": "问题", "title": "稳定性不足",
     "points": ["40 °C 下 100 h 衰减", "机制不明"], "source": "[S1]"},
    {"id": "M1", "role": "方法", "title": "界面处理",
     "points": ["2 层涂覆", "对照组未处理"], "source": "[S2]"},
    {"id": "R1", "role": "结果", "title": "寿命提升",
     "points": ["保持率 90%", "寿命 300 h"], "source": "[S3]"},
    {"id": "C1", "role": "结论", "title": "机制成立",
     "points": ["可放大验证"], "source": "[S4]"}
  ]
}
JSON
cat > material.txt <<'TXT'
[S1] 40 °C 下 100 h 衰减，机制不明。
[S2] 2 层涂覆，对照组未处理。
[S3] 保持率 90%，寿命 300 h。
[S4] 机制成立，可放大验证。
TXT
python "$SKILL_DIR/scripts/verify_sources.py" spec.json material.txt out --strict-numbers
python "$SKILL_DIR/scripts/render_abstract.py" spec.json out
python "$SKILL_DIR/scripts/validate_outputs.py" spec.json out --kind abstract --preflight out/preflight.json
python "$SKILL_DIR/scripts/assemble_result.py" spec.json out
```

预期：四步 rc=0，`out/result.json` 的 `status=complete`，`out/figure.svg` 有 16 个 `<text>`（标题 1 + Q1/M1/R1 各 4 个 + C1 的 3 个），`provenance.json` 4 个 panel 全部带 source。此示例在本地实测通过（verify/render/validate/assemble 均 rc=0）；正式案例请以 `/input/case.json` 的实际材料为准。

## Validation

机械闸门（全部读真实文件，不看自述）：

| 闸门 | 脚本 | 通过条件 | 失败表现 |
|---|---|---|---|
| 来源锚定 | `verify_sources.py` | 每个 panel 的 `source` 非空、非 UNSPECIFIED，且（去空白后）出现在材料中 → `all_anchored=true` | rc=1，`source_check.json.problems` 列出 group/id/原因 |
| 数字锚定 | `verify_sources.py --strict-numbers` | `points` 中每个数字 token 都出现在材料中 → `numbers_all_anchored=true` | rc=1，`numbers_unanchored` 列出 panel/point/number |
| 四要素 | `validate_outputs.py --kind abstract` | `role` 覆盖 问题/方法/结果/结论（别名表） | rc=1，check 名为 `four elements present...` |
| 可编辑文本 | 同上 | SVG `<text>` 数 ≥ `2×panels + 标题` | rc=1 |
| DPI | 同上 | PNG `pHYs` ≥ `export.dpi` | rc=1（读不到 DPI 也判失败） |
| 产物完整性 | 同上 | PNG 块结构到 IEND；PDF 有 `%PDF` 与 `%%EOF` | rc=1（截断文件会被抓住，即使 DPI 元数据仍可读） |
| 截断记录 | 同上 | `points>4` 的 panel 在 provenance 中 `truncated=true` | rc=1（不允许静默截断） |
| 结果装配 | `assemble_result.py` | `status=complete` 需 `all_pass` 且 `all_anchored` | `status=partial` + `limits` |

`source_check.json` 与 `preflight.json` 只做机械一致性检查，**不认证科学正确性**；科学判断仍需人工/评审。

## Failure modes

- **材料缺关键数值**：不要补造。`points` 里写「未报告/缺失」，并在 `limits` 或交付说明中标注；`--strict-numbers` 会把编造数字直接拦成 rc=1。
- **来源锚点找不到**：`source` 必须是材料里的逐字片段；不要写「文献推测」「常识」。rc=1 时先改 `source`，不要绕过。
- **面板溢出（已知限制）**：文字固定 7.5 pt，**不自动换行、不自动缩字号**；`points` 超过 4 条按 `min(4,·)` 截断（V3 会把截断写进 provenance 与 result.json，但不会画出来）。长要点请压到约 16 个汉字 / 30 个 ASCII 字符内；8 panel 以上建议加大画布或拆图。
- **字体缺失**：`fig_common` 把 Microsoft YaHei / SimHei / Noto Sans SC 等 CJK 字体置首。若运行环境一个 CJK 字体都没有，PNG/PDF 会出现缺字方框；SVG 仍保留正确 Unicode `<text>`。用 `font-discovery`（若官方环境提供）或 `matplotlib.font_manager` 先探测再选字体。
- **空 panels**：`panels=[]` → `render_abstract.py` rc=2，不产图。
- **非法 JSON / 文件不存在**：rc=2，stderr 一行 `ERROR: invalid input: ...`，无 traceback。
- **损坏产物**：PNG/PDF 被截断 → `validate_outputs.py` rc=1（PNG IEND / PDF %%EOF 检查）。重新渲染即可，不要手改二进制。
- **多任务连续**：每案单独 outdir，脚本无跨进程状态；同进程连续调用 `render()` 也会 `plt.close(fig)`，实测 3 连跑 case_id 不串。
- **官方 case.json 字段未知**：不要假设字段名。先读 `/input/case.json` 与 `task.md`；把 `output_contract` 原样透传给 `assemble_result.py --contract`；缺失字段如实标 `null`/`unknown`，不编造。

## Hard constraints

- **不编造数字/实体/关系**：只画材料里有的；数字必须能在材料中逐字找到（strict 模式硬拦）。
- **不手写 result.json**：必须由 `assemble_result.py` 从真实文件装配；`status` 不由人填。
- **不改输入材料**：只写 `outdir`；`source_material.txt` 只做逐字摘录。
- **版式确定性**：同一 spec 必须复现同一结构（`provenance.json.spec_sha256` 锁定输入）；禁止调用生图模型或随机布局。
- **可编辑优先**：SVG 必须保留 `<text>`（`svg.fonttype="none"`）；不得只交 PNG 截图。
- **Skill 内不放正式产物**：`skill/` 只含 `SKILL.md` 与脚本；`works/`、`tests/` 是本地证据，不冒充官方答案。
- **不伪造 GITHUB_URL**：未取得公开仓库前不写 `GITHUB_URL.txt`。

## 官方运行时资源与本地差异（如实标注）

| 官方资源（平台清单） | 本 Skill 的用途 | 本地实测 |
|---|---|---|
| `scientific-python` | matplotlib 渲染与字体度量 | ✅ Python 3.11.9 + matplotlib 3.8.2 |
| `font-discovery` | 探测可用 CJK 字体、避免 tofu | ❌ 本地无该服务；改用 `matplotlib.font_manager` 探测，实测 Microsoft YaHei / Noto Sans SC / SimHei 可用，渲染无缺字告警 |
| `office-renderer` | 渲染 Office/PPTX 预览 | ❌ 本地无该服务；本 Skill **不产 Office 文件**，SVG/PNG/PDF 由 matplotlib 直接导出，不依赖该服务 |
| `pdf-text-tool` / `pdf-render-tool` | 读取 PDF 材料 / 预览 | ⚠️ 本地未提供；材料为文本时直接读，PDF 材料需在官方环境用该工具抽取后再锚定 |
| `official-deepseek-harness` | 官方评测执行 | ⚠️ 本地未运行（无隐藏 `/input/case.json`）；接口按 `task.md` 的 runtime contract 设计 |

本题 `task.md` 指向 `environment/resources.yaml`，但本地 `official_tasks/CH05_.../` 只有 `task.md`、`challenge.json`、`config.json`，**未提供该 yaml**，因此上表以平台规则采集表为准；官方环境是否预装上述服务未实测。

## Budget

- 纯本地 CPU 计算：4 panel < 3 s，8 panel < 5 s（本机实测 1.1–2.1 s/案例，含 PNG 300 dpi）。
- 无 LLM 生图调用、无网络依赖；一次完整管线（4 步）约 2–4 s。
- 产物体积：SVG 9–21 KB，PDF 42–90 KB，PNG 124–276 KB（8.5×5 或 9×6 in @300 dpi）。
- 依赖：Python ≥ 3.9，matplotlib ≥ 3.6（本机 3.8.2），Pillow 仅用于读图检查（可选）。脚本共 10 个 `.py`，合计约 60 KB，远低于官方 50 文件 / 500 KB / 2 MB 限制。

## 文件与版本

- `scripts/`：与共享模块 `Shared_Skills/` **逐字节一致**（V3 已把 V2 的 `layout.cols` 与跨行 elbow 增强合并回共享 `render_abstract.py`，并新增 PNG/PDF 完整性、四要素、截断登记、数字锚定检查）。
- 未使用脚本（`build_pptx.py` / `render_chart.py` / `render_schematic.py` / `inspect_template.py` / `extract_pdf.py`）为共享模块，随包保留以保持字节一致，本 Skill 不调用。
- 版本：V4（2026-12-10）。旧回归 74/74 通过；V4 6/6 通过（四 panel 正例、20 个文本块实测、缺结论、五点截断、假数字、长标题溢出）。本地案例为明确标注的 synthetic 夹具，不代表官方得分，未提交。
