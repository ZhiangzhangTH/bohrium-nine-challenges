# Bohrium Playground 九题学术作图 / 学术汇报 Skill 作品集（V4）

本仓库收录玻尔（Bohrium）Playground 九道赛题的 Skill 作品。当前九个 `skill/` 目录为 **V4**；旧 `tests/`、`works/`、`final_report.md` 等保留为 V3 历史档案，不代表 V4 的完整复现夹具。V4 本轮验收摘要见 [V4_VALIDATION.md](V4_VALIDATION.md)。

每个 Skill 包含：

- `SKILL.md`：适用边界、契约优先流程、验证与失败处理；
- `scripts/`：确定性审计、渲染、编辑和结果组装脚本；
- `references/`：接口、环境或图形语法等稳定参考（按题需要）。

## 九题一览

| 目录 | 赛题 | challenge_id | V4 核心产出 |
|---|---|---|---|
| `Challenge_01` | 科研示意图生成与编辑 | `challenge-98e5a474` | 来源覆盖、关系语义、节点框与箭头几何审计 |
| `Challenge_02` | 科研数据图表生成与编辑 | `challenge-1bd90d8a` | Decimal 源表—spec—Matplotlib artist 全链路核对 |
| `Challenge_03` | 生物机制图与通路图 | `challenge-83d4f050` | 机制关系、跨区室转运、反馈环与布局证据 |
| `Challenge_04` | 实验装置与技术路线图 | `challenge-9034312d` | 端口/方向/回流/步骤链与可执行管线 |
| `Challenge_05` | Graphical Abstract | `graphical-abstract-7030fff2` | 四角色图文摘要与真实文本 Bbox 测量 |
| `Challenge_06` | 论文转学术 PPT | `ppt-c7b80f0d` | 论文物理页码、五角色叙事与真实图像嵌入 |
| `Challenge_07` | 学术 PPT 生成与编辑 | `ppt-6ad93034` | scoped 编辑、未请求页面 XML 与主题/母版保持 |
| `Challenge_08` | 学术汇报内容组织 | `challenge-20870c35` | 时长页预算、证据强度、问答备注与视觉证据 |
| `Challenge_09` | 学术 PPT 模板与格式适配 | `ppt-710fbc72` | 模板部件 c14n 保持与原图等比嵌入 |

## V4 共同设计

- **契约优先**：先读取 `/input/case.json` 的 `output_contract`，镜像真实字段；缺字段或缺证据时不得标记 `complete`。
- **来源可追溯**：实体、关系、面板、页面和图像分别锚定原文；空材料不能 vacuously pass。
- **真实几何与内容检查**：节点矩形、文本 Bbox、Matplotlib artist、PPTX shape/XML 和嵌入 blob 均从实际对象或保存后的文件回读。
- **确定性失败**：语义失败先阻止渲染；构建、布局、视觉或契约失败均降级并给出原因。
- **可编辑交付**：SVG 保留 `<text>`；PPTX 使用原生形状、文本和图像，不以整页截图冒充可编辑稿。

## 运行

每题以各自 `skill/SKILL.md` 的 V4 单入口为准。例如：

```bash
python Challenge_01/skill/scripts/run_schematic_v4.py spec.json source_material.txt out/ --strict-numbers
python Challenge_06/skill/scripts/run_deck_v4.py slidespec.json source_material.txt out/ --profile paper --strict-numbers
python Challenge_08/skill/scripts/run_deck_v4.py slidespec.json source_material.txt out/ --profile report --strict-numbers
```

平台运行时使用 POSIX 路径 `/skills/weekly-skill`、`/app/work` 和 `/app/output`，不要把 Windows 路径写入 Skill。

本地 PPT 视觉 QA 使用 **WPS Presentation**，不是 Microsoft Word/PowerPoint；WPS 不属于任何 Skill 的运行依赖。运行期仍应使用平台指定的 office-renderer。

## 边界说明

- V4 本地验收使用公开论文材料或明确标注的合成夹具，不是组织方隐藏案例，不能据此推断平台得分。
- 253/253 独立审计和 20/20 测试套件是本地结果，不等于平台评分或提交成功。
- 公开仓库更新不代表已正式提交；平台状态必须另行核实。
