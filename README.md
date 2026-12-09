# Bohrium Playground 九题学术作图 / 学术汇报 Skill 作品集

本仓库收录玻尔（Bohrium）Playground 九道赛题的 Skill 作品与本地运行证据。每题一个目录，包含：

- `skill/`：可加载的 Skill 本体（`SKILL.md` + `scripts/` + `references/`，纯文本）
- `works/`：本地真实运行产物（SVG/PNG/PDF/PPTX 与 provenance/evidence/result.json）
- `final_report.md`：该题最终测试报告
- `official_checklist.md`：对照官方题面的逐项核对
- `quality_assessment.md`：按官方评分维度的证据/缺证据清单
- `changelog_v2_v3.md`：版本变更说明

## 九题一览

| 目录 | 赛题 | challenge_id | 产出 |
|---|---|---|---|
| `Challenge_01` | 科研示意图生成与编辑 | `challenge-98e5a474` | 可编辑 SVG + PNG/PDF + provenance |
| `Challenge_02` | 科研数据图表生成与编辑 | `challenge-1bd90d8a` | 柱/折线/散点/热图 + PNG/PDF |
| `Challenge_03` | 生物机制图与通路图 | `challenge-83d4f050` | 关系语义图 + 图例 + provenance |
| `Challenge_04` | 实验装置与技术路线图 | `challenge-9034312d` | 装置/路线图 + 方向与步骤编号 |
| `Challenge_05` | Graphical Abstract | `graphical-abstract-7030fff2` | 单页四要素版式 + 导出件 |
| `Challenge_06` | 论文转学术 PPT | `ppt-c7b80f0d` | PPTX + 页级证据映射 + 真实预览 |
| `Challenge_07` | 学术 PPT 生成与编辑 | `ppt-6ad93034` | PPTX + 备注 + 真实 PDF/PNG |
| `Challenge_08` | 学术汇报内容组织 | `challenge-20870c35` | 听众/时长适配 + 问答口径 |
| `Challenge_09` | 学术 PPT 模板与格式适配 | `ppt-710fbc72` | 版式占位符真实继承 + 继承记录 |

## 共同设计

- **确定性渲染**：同一份输入 spec 复跑得到相同的结构；SVG 保留真实 `<text>`（可编辑，不转曲）。
- **来源可追溯**：每个实体/关系/面板/页面都带 `source`；`verify_sources` 机械校验 source 是否真的出现在来源材料中。
- **校验决定状态**：`result.json` 的 `status` 由 `preflight.all_pass` 与 `source_check.all_anchored` 共同决定，不由模型乐观填写。
- **异常显式**：输入 JSON 损坏、缺必需字段、来源不可锚定、产物截断，均有明确退出码与失败项。

## 运行

单题自测（以题 1 为例）：

```bash
python Challenge_01/tests/run_tests.py
```

PPT 题的本地渲染（可选，需要 Microsoft PowerPoint 或 LibreOffice）：

```powershell
powershell -ExecutionPolicy Bypass -File Challenge_07/skill/tools/render_preview.ps1 `
  -Pptx Challenge_07/works/<case>/presentation.pptx -OutDir Challenge_07/works/<case>
```

## 边界说明

- `works/` 中的案例输入是本地构造的**合成夹具**，用于验证管线、机械校验与导出，不代表官方隐藏案例结果。
- 未在 Bohrium Harbor 评测环境中运行过；官方 `output_contract` 字段与评分细则未公开。
- 页面上仅含文字要点与图号引用，未嵌入论文原图；这是已知能力边界，各题 `quality_assessment.md` 中有记录。
