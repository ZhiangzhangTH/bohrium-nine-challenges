---
name: academic-ppt-template-adapter
description: 把论文或科研材料适配进真实 PowerPoint 模板，生成可编辑 PPTX；适用于必须保留母版、版式、主题、占位符或既有页面的学术汇报。回读验证继承关系与模板保真，嵌入有逐字来源的真实论文图，按 output_contract 组装结果。若任务主要是逐对象修改既有幻灯片而非套模板，应使用编辑型演示 Skill。
---

# 学术 PPT 模板与格式适配（V4）

输入论文/材料与真实 `.pptx/.potx`，输出原生可编辑演示件。模板是约束源，不是配色参考；页面主张必须有来源，关键方法与结果尽量使用原论文图表作为直接证据。

## 输入、输出与依赖

- 读取 `/input/case.json`、`task.md`、论文/数据和任务指定的模板。以原始 `output_contract` 为准，不把本说明中的示例字段当成固定契约。
- 工作文件放 `/app/work`；最终 PPTX、PDF/PNG 预览、证据、检查结果与 `result.json` 放 `/app/output`。
- Python 3.9+、`python-pptx`（实测 1.0.2）、`lxml`、Pillow。平台用 `office-renderer` 渲染、`font-discovery` 查字体；运行期不得调用本机 Word/WPS。
- `apply_template.py` 是主入口；`slide_visuals.py` 管图像，`template_fidelity.py` 管模板保真，`science_ir.py` 管来源，`result_contract.py` 管最终契约。

## Workflow

1. **读契约与任务约束。** 提取固定页数、受众、时长、必须使用的模板/起始 deck、交付文件名和全部 `output_contract` 字段。页数不可因内容较多而擅自增加。
2. **读真实材料。** 解析论文正文、图注、表格与图像；数据图使用实际源数据。材料缺失、无法判断和运行失败分开记录，不凭领域标签补造事实。
3. **解析模板而非猜版式。**
   ```bash
   python /skills/weekly-skill/scripts/inspect_template.py /input/template.pptx /app/work
   ```
   从 `template_info.json` 选择真实 master/layout，读取 TITLE/BODY/FOOTER/SLIDE_NUMBER 的 idx 和几何。槽位不足时换用合适版式或明确降级，不改母版、不退回手写正文框。
4. **先写叙事与证据，再排版。** 在 `/app/work/slidespec.json` 中逐页写一个中心主张、支撑要点/图像、讲稿和来源。封面由 `title/subtitle` 生成，`slides[]` 为内容页。每页 `source` 用：
   ```json
   {"quote": "材料中连续逐字原文", "figure": "Fig. 2a-b", "page": 3}
   ```
   书目信息不能替代内容原文；额外事实放进 `claims[]` 并各自锚定。`source_inventory/used_source_ids` 记录必需证据是否被遗漏。数值应能在对应 quote 中找到。
5. **嵌入真实视觉证据。** 双栏页把 `visual` 放在右栏，`columns.right` 置空；左栏保留提炼要点。单栏页使用 `visual` 时不再放 `bullets`。示例：
   ```json
   "visual": {
     "path": "assets/fig2.png",
     "caption": "Fig. 2 · Pairformer 与扩散模块",
     "source": "Fig. 2: Architectural and training details."
   }
   ```
   `path` 相对 slidespec 所在目录，支持 PNG/JPEG。PDF/矢量原图先用平台渲染工具转成真实 PNG；不得用自制示意图冒充原图。图片等比例居中，不拉伸、不裁掉坐标轴或图例，并写入来源替代文本。
6. **机械来源审计。**
   ```bash
   python /skills/weekly-skill/scripts/science_ir.py /app/work/slidespec.json \
       /app/work/source_material.txt /app/output --strict-numbers
   ```
   `source_not_found`、必需来源遗漏或数值无出处必须修正；`source_check.ok=false` 时不能交付 `complete`。
7. **套用模板并回读。**
   ```bash
   python /skills/weekly-skill/scripts/apply_template.py /app/work/slidespec.json \
       /app/output --template /input/template.pptx
   ```
   脚本新增页面、写入真实占位符、嵌入图片，保存后重新打开 PPTX，输出 `template_inheritance.json`、`template_fidelity.json`、`evidence.json` 和 `slides_text.txt`。既有模板页保留，并与新增页分开报告。
8. **独立预检。**
   ```bash
   python /skills/weekly-skill/scripts/validate_outputs.py /app/work/slidespec.json \
       /app/output --kind pptx --preflight /app/output/preflight.json
   ```
9. **按原始契约组装，不手写 result.json。**
   ```bash
   python /skills/weekly-skill/scripts/result_contract.py /app/work/slidespec.json \
       /app/output --contract /input/case.json --required presentation.pptx \
       template_inheritance.json template_fidelity.json evidence.json
   python /skills/weekly-skill/scripts/apply_template.py --finalize /app/output
   ```
   把每个契约字段的实际值写进 `spec.contract_values`；组装器将其镜像到结果根部。状态只能由文件、预检、来源、继承与保真检查决定，失败只能降级为 `partial` 并列出 `limits`。
10. **真实渲染复核。** 用 `office-renderer` 导出 PDF 和逐页 PNG，检查图像清晰度、文本溢出、遮挡、字体替换与模板一致性。无渲染器时明确记 `renderer_available=false`；本地 QA 可用 `local_tools/render_preview_wps.ps1` 调 WPS，但它不属于提交运行包。

## Validation

| 检查 | 通过条件 |
|---|---|
| 页面与模板 | 页数满足任务；新增页 `slide_layout.name`、master 与目标一致；页面尺寸不变 |
| 占位符继承 | 标题/正文/页脚是真实 `p:ph`，idx 正确，页面 `spPr` 无显式 `xfrm`；页码是 `slidenum` 域 |
| 正文形态 | 非占位符文本框数量为零；项目符号来自版式 `lstStyle` |
| 图像真实性 | 指定图片恰好嵌入一次；嵌入字节与源文件 SHA-256 一致；替代文本含来源 |
| 图像几何 | 图片位于声明正文区内，纵横比误差不超 0.002，不与文字争用该区域 |
| 模板保真 | theme、master、layout、既有 slide 及关系部件的规范化 XML 哈希不变；版式/占位符签名不变 |
| 来源 | 每页和每个额外 claim 的 quote 是材料连续逐字子串；必需来源无遗漏，数值有出处 |
| 可编辑与渲染 | PPTX 可重新打开、文本/图片/占位符可编辑；PDF/PNG 来自真实渲染而非伪造 |
| 契约 | `case_id` 与全部原始 `output_contract` 字段有实际值；文件非空，缺失字段导致 `partial` |

这些检查证明结构、来源和文件事实，不替代科学内容与演讲质量的 LLM 评审。

## Failure modes

| 症状 | 处理 |
|---|---|
| 模板/版式/占位符缺失 | 列出可用版式或缺失 idx；换真实版式，不能用手写文本框伪装继承 |
| 图片不存在或格式不支持 | exit 2，指出实际解析路径；先取得/转换真实图片 |
| 图片与文字争用同一栏 | exit 1；移动文字、换版式或精简，不叠加覆盖 |
| 主题、母版、版式或既有页被改 | `template_fidelity.all_pass=false`，结果降级；恢复模板部件 |
| 文字估算溢出 | 在声明字号阶梯内下探；到下限仍溢出则 `needs_split=true`，按固定页数约束精简内容，不压到不可读 |
| 字体缺失 | 保留模板字体声明并记录替换风险；不随意改主题字体冒充一致 |
| 来源缺失/无法逐字定位 | 标 `missing_information` 或修 spec；`result.status=partial` |
| 渲染器不可用 | 保留可编辑 PPTX 和结构报告，明确渲染一致性未验证 |

## Hard constraints

1. 不从零重建一个“看起来像”的模板；不擅自改母版、主题、页面尺寸或既有页面。
2. 不把参考文献标签当作事实锚点；不编造图片、数值、模板状态、渲染结果或平台分数。
3. 不用图片占位符的文件名代替真实嵌入；不把文本项目截图当作可编辑正文。
4. 固定页数优先于自动加页；每张科学图保留图号、来源和必要图例。
5. 每次运行重新读取实际输入；不得携带预制案例答案。
6. 本地 WPS 仅用于视觉验收，不是运行依赖；提交包不得包含二进制文档。

## Budget

在 64 requests / 900 s 内先完成最小可用 deck、来源审计和 `result.json`，再增加图像与逐页优化。模板解析、构建、回读与保真检查均为秒级；主要预算用于论文证据选择、固定页数内的叙事压缩和渲染复核。

## 本地验证记录

- 原 V3 回归：14/14 用例、162/162 断言通过。
- V4 对抗测试：9/9 通过，覆盖真实原图、图片缺失、区域冲突、主题篡改、既有页保留和契约 `limits` 键冲突。
- 真实材料案例：AlphaFold 3 原论文 Fig. 1/Fig. 2，7 页 PPTX；WPS 实际导出 7 页 PDF 与 7 张 PNG。该案例不是平台正式案例，也不代表平台得分。
