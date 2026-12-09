# SUBMISSION — 学术 PPT 模板与格式适配（ppt-710fbc72，V3）

## 好任务

科研人员拿到一个课题组/会议的 PPT 模板，需要把论文内容放进去，并且**继续可编辑**。
现实中的失败方式很具体：论文段落被粘进默认模板，母版与版式根本没有被继承；
文本框溢出后靠把字号压到不可读来硬塞；只修好封面和前三页；导出 PDF 后字体被替换。
本题的价值在于把「模板套用」从观感问题变成**可回读验证的结构问题**：
每页用的是哪个版式、内容进了哪个 `p:ph`、页脚是不是真的 FOOTER 占位符。

## 好作品

`skill/` 是一个可被 Agent 调用的 Skill（14 个文本文件，122,141 B）：

- `SKILL.md`：Workflow / Validation / Failure modes / Hard constraints / Budget，
  含标注「示例（synthetic）」的最小调用示例。
- `scripts/apply_template.py`：本题唯一新增脚本。按版式名 `add_slide(layout)`，
  把标题/正文写入克隆出的真实占位符，把页脚/页码从版式 materialise 成
  `ftr idx=11` / `sldnum idx=12`，保存后**重新打开** pptx 逐页断言
  `slide_layout.name`、`is_placeholder`、`placeholder_format.idx`、无 `xfrm`、
  0 个手写文本框，输出 `template_inheritance.json`。
- `scripts/` 其余 10 个共享脚本与平台 `Shared_Skills/` **逐字节一致**，未改动
  `build_pptx.py`，不影响其他题目。

输入：`slidespec.json` + `source_material.txt` + `template.pptx`。
输出：`presentation.pptx`、`template_inheritance.json`、`evidence.json`、
`slides_text.txt`、`template_info.json`、`source_check.json`、`preflight.json`、
`result.json`（`status` 由 `preflight`、`source_check` 与继承断言共同决定）。

适用条件：模板需具备 TITLE/BODY/FOOTER/SLIDE_NUMBER 占位符；缺哪个会 exit 1
并指出 idx，**不会**退回手写文本框。

## 好效果

本地实跑（4 个案例：AlphaFold 3 主案例、紧凑版、长标题压力版、来源缺失负例）：

- 20 页、43 条内容占位符记录：`is_placeholder=True` 且 idx 匹配 **100%**；
- 全册手写文本框 **0**；页脚 **20/20** 来自 `ftr idx=11`；页码 **20/20** 为
  `slidenum` 域；
- 逐页断言 **309/309**、全局断言 **16/16**；`tests/run_tests.py` 162/162；
  `stress_harness.py --kind pptx` 9/9；
- 对照 V2：V2 每页 `layout='Blank'`（V2 测试日志），V3 每页命中目标版式。

**未验证**：本机无 soffice/LibreOffice、平台 `office-renderer` 不可用，
`pptx → PDF/PNG` 的渲染一致性未验证（`renderer_available=false`）；
本作品不声称导出件与 pptx 渲染一致。

GitHub 公开链接：**未提供**（无可公开仓库，不编造 `GITHUB_URL.txt`）。
