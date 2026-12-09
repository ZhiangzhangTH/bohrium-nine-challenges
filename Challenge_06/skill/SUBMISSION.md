# SUBMISSION — 论文转学术 PPT（ppt-c7b80f0d）

## 好任务

论文是连续叙述，学术汇报是页级离散表达。真实痛点是：把论文摘要和正文按顺序
贴进页面，主线丢了；图号与正文引用错位；数字/单位在搬运中被改写；模板被覆盖；
备注缺失或复述页面；导出后字体替换、版面崩坏。这道题要求的是**结构重写**：
一页一个主张，主张背后挂到论文的具体页、图、表或段落，并且成品可编辑、可播放、
可由他人复跑。它值得做，因为这是每个科研组每周都在做、却很少被认真工程化的
转换。

## 好作品

`skill/SKILL.md` + `skill/scripts/`（10 个确定性脚本）+ `skill/references/`。

用法（完整步骤见 SKILL.md）：

1. 读 `/input/case.json` 与 `task.md`，拿到论文 PDF 与 `case_id`/`output_contract`。
2. 抽取：平台 `pdf-text-tool`（扫描版用 `ocr-tool`），本地回退
   `extract_pdf.py` → `paper.json`。
3. 按 SKILL.md 规则 + 模型抽「问题→方法→结果→限制→结论」主线与页级主张；
   每页 source 写成 `[Page N] <原文行>`，定位页码并携带 Fig/Table 号。
4. 写 `slidespec.json` + `source_material.txt`。
5. `verify_sources.py`：source 必须能在论文原文中机械回查。
6. `build_pptx.py`：生成可编辑 pptx（原生文本框 + speaker notes）、
   `evidence.json`、`slides_text.txt`。
7. `validate_outputs.py --kind pptx`：5 项结构预检。
8. 平台 `office-renderer`：pptx → PDF/PNG 真实预览，写入 `render_note.json`；
   无渲染器时如实标 `renderer_available=false`。
9. `assemble_result.py`：脚本组装 `result.json`（禁止手填）。

输入输出、退出码、失败处置见 `references/interface.md` 与
`references/tool_adapters.md`。适用：期刊/预印本/会议论文 → 组会、答辩预讲、
会议 talk。不适用：论文精读结论生产、统计图重绘、写作润色。

## 好效果

本地实测（`works/` 与 `tests/`，不随上传包）：

- 4 个合成论文案例（光催化、电池正极、菌根碳循环、负例）：3 个 `complete`，
  1 个按预期 `partial`；四步退出码 0/0/0/0 与 1/0/1/0 均符合预期。
- 16/16 条正向 source 的 `[Page N]` 解析到该行真实所在页；负例的 UNSPECIFIED
  与不存在的 Fig. 9Z 被 verify + validate 双重拦截。
- 11 组 / 107 条断言通过；跨题压力 9/9 通过（40 页、CJK、非法输入、截断、
  多任务、脚本 drift）。
- 同一 spec 连续 build 两次，`slides_text.txt` 与 `evidence.json`（除时间戳）
  完全一致。

**未证明**：官方隐藏案例的科学正确性、模板母版适配、真实渲染、相对基础 Agent
的增益、Harbor 稳定性。上传包 16 个文本文件、约 95 KB、无 symlink；本地无
`office-renderer`/soffice，所有案例 `renderer_available=false`。
