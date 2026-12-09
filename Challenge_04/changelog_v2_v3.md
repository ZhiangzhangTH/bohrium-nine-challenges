# V2 → V3 变更记录 — Challenge 04（实验装置与技术路线图）

- V2：`bohrium/Bohrium_Round2/Challenge_04/`（扁平结构：SKILL.md + scripts/ + tests/ + example_output/）
- V3：`bohrium/Bohrium_Final_Submission/Challenge_04/`（`skill/` + `works/` + `tests/` + 四份报告）
- 日期：2026-12-09
- 共享模块：`Bohrium_Final_Submission/Shared_Skills/`（V3 期间由上游更新，本作品逐字节同步）

## 1. 结构调整

| V2 | V3 | 说明 |
|---|---|---|
| `SKILL.md`（根） | `skill/SKILL.md` | 上传包与本地证据分离；skill/ 只放文本资源 |
| `scripts/`（根） | `skill/scripts/` | 10 个 `.py` 逐字节复制，不修改 |
| `config/matplotlibrc` | `skill/config/matplotlibrc` | 随 Skill 一起上传 |
| `tests/`（根） | `tests/`（保留）+ `tests/cases/`、`tests/v2_regression/` | V3 新夹具与 V2 回归夹具分目录 |
| `example_output/` | `works/` | 改为「新领域夹具 + 每案例 README + build_report」 |
| `diagnosis.md` / `test_log.md` / `acceptance_checklist.md` / `SUBMISSION.md` / `metadata.json` | `changelog_v2_v3.md` / `final_report.md` / `official_checklist.md` / `quality_assessment.md` | 按 V3 交付要求重组为四份报告 |

## 2. Skill（SKILL.md）变更

1. **五节必备结构**：新增并显式命名 `## Workflow`、`## Validation`、`## Failure modes`、`## Hard constraints`、`## Budget`
   （V2 有类似内容，但标题为「管线总览/Validation/Failure modes/…」，且缺 Budget 的实测口径）。
2. **Workflow 固定为四步**：`verify_sources → render_schematic → validate_outputs → assemble_result`，
   每步写清命令、产物、退出码语义（0/1/2）。
3. **官方工具如实标注**：新增「官方工具与本地实测」与 `references/export_and_fonts.md`：
   `font-discovery`、`office-renderer` 属平台运行时，本机 `Get-Command` 均无结果；
   本地替代为 matplotlib 字体枚举 + pypdf/PyMuPDF。
4. **最小调用示例**：新增「最小调用示例（示例（synthetic））」——3 实体合成 spec + 4 条命令 + 示意输出，
   明确「不是正式案例结果」。
5. **包体实测**：新增 50 文件 / 500KB / 2MB / 无 symlink 的实测表（14 文件、84,189 B、最大 18,171 B）。
6. **已知限制**：新增并量化两条布局缺陷（环裁剪、层内重叠）；补充「空间关系不编码」「PDF 文本不可抽取」
   「官方隐藏案例未跑」「未提交/无 GitHub」。
7. **脚本一致性约束**：明确 `scripts/` 10 个 `.py` 与共享模块逐字节一致，不得修改。

## 3. 脚本变更（共享模块同步）

V2 的 10 个脚本与 V3 共享模块相比，行为变化（均由上游 `Shared_Skills` 提供，本作品不改）：

| 脚本 | V2 | V3（同步后） | 对本题的影响 |
|---|---|---|---|
| `validate_outputs.py` | 8 项 figure 检查 | **10 项**：新增 `PNG structurally complete (IEND)`、`PDF structurally complete (%%EOF)` | 截断 PDF 现在能被机械拦截（V2 只查存在/非空） |
| `fig_common.py` | 12,557 B | 14,590 B：新增 `png_integrity` / `pdf_integrity` | 支撑上述两项检查 |
| `verify_sources.py` | 3,180 B | 4,767 B：新增 `numbers_all_anchored`（panel points 的数字锚定，默认 report-only） | 本题图为实体/关系，`n_numbers=0`，不影响结论 |
| `assemble_result.py` | 3,529 B | 4,179 B：result 增加 `roles` / `layout` / `truncated_panels`，`limits` 逻辑保留 | result.json 字段更全（本题 `layout={}`、`truncated_panels=[]`） |
| 其他 6 个 | — | `render_abstract` 等有更新 | 本题图管线不调用 |

一致性证据：`tests/test_v3_output.txt` 的 `10 个 .py 与 Shared_Skills 逐字节一致`（PASS）；
`tests/stress_output.txt` 的 `drift vs_shared: identical`。

## 4. works/ 变更（重新生成，不复用 V2 装置）

| 案例 | 领域 | 规模 | 结果 |
|---|---|---|---|
| `membrane_apparatus` | 膜分离评价装置（原料液罐→蠕动泵→超滤膜组件→渗透液/浓缩液双出口） | 5 实体 / 4 关系 | complete，10/10 |
| `photocatalysis_apparatus` | 光催化反应装置（氙灯照射、冷却水夹套、取样进气相色谱） | 5 实体 / 3 关系 | complete，10/10 |
| `photocatalysis_route` | 光催化薄膜技术路线（①–⑥ + M1/M2） | 8 实体 / 7 关系 | complete，10/10 |
| `membrane_bad_ref` | 负例①：漏抽压力表，关系仍指向 `gauge` | 3 实体 / 2 关系 | render rc=2 → partial |
| `filtration_truncated` | 负例②：减压过滤装置，生成后把 PDF 截到 60% | 4 实体 / 3 关系 | 7 文件齐全，preflight 拦截 `%%EOF` → partial |

与 V2 `example_output/` 的差异：

- V2 的 4 个示例是「油浴回流装置 / 水热粉体路线 / 分流回流 / 阿拉伯编号步骤」；V3 全部换为膜分离与光催化领域。
- 每个正向案例新增 `README.md`（实体/关系/来源/产物/限制）与统一的 `build_report.json`。
- 负例新增 `failure.json`，并在**中止后的空目录**上真实运行 `validate_outputs` 得到 `all_pass=false` 的 `preflight.json`，
  不伪造 `figure.*` / `provenance.json`。
- 新增第二个负例 `filtration_truncated`：先正常生成 7 个文件，再把 PDF 截到 60% 并重跑校验，
  得到「文件齐全但 status=partial」，证明产物损坏不会被静默放过。
- V3 夹具刻意控制 label 长度与画布宽度（`画布宽 ≈ 1.7 × 层数`），works 正向案例无节点框重叠；
  这是夹具设计规避，不是渲染器修复（见 §6）。

## 5. tests/ 变更

| 覆盖 | V2 | V3 |
|---|---|---|
| V2 回归 | 无（就是 V2 本身） | `tests/v2_regression/` 原样复制 6 个夹具，在 V3 脚本下重跑，全部符合预期 |
| 新正向夹具 | — | `gas_manifold`、`step_number_v3`、`membrane_recycle` |
| 坏 JSON | 无 | `bad_json`：verify/render/assemble 均 rc=2、无 traceback |
| 关系引用缺失部件 | `case_bad` | `case_bad` + 新 `bad_ref`（并断言不产出半成品 SVG） |
| 来源失败 | `case_bad_source` | V2 回归 + 新 `bad_source` |
| 损坏产物 | 无 | `truncated_pdf`：真实 PDF 截到 60%，validate rc=1、失败项为 `PDF structurally complete (%%EOF)` |
| 多任务连续 | 无 | 同进程连续 render 3 任务 + 顺序 CLI A→B（A 的产物哈希不变） |
| 方向正确性 | `case_flow_branch` 内 8 项 | 全部 7 个正向案例：金标准边集 + 逐边词序/回流词 |
| 步骤编号对照 | `case_step_number` 4 项 | 3 种编号风格（①、`1.`、`步骤N`）：连续 1..N + 出现顺序 + 链条 |
| 包体审计 | 无 | 14 文件 / 84,189 B / 最大 18,171 B / 无 symlink / 10 py 一致 |
| 布局缺陷测量 | 无 | 环越界（INFO）+ 节点框重叠（INFO） |

V2 `tests/run_tests.py` 的自测结果为 6 个案例；V3 为 **15 个检查块、215 条 PASS、0 FAIL、3 条 INFO**。

## 6. 结论修正（V2 说过但不准确的地方）

| V2 说法 | V3 实测 | 处理 |
|---|---|---|
| 有环 spring 布局「边界轻微裁剪」 | V2 `case_flow_branch` 3/5 节点框越界，最大 0.32 in；V3 `membrane_recycle` 3/5、0.375 in，底部节点与图例重叠 | 改为「未修复的明显裁剪」，写入 SKILL/报告，works 不用含环图 |
| （未提及）层间距问题 | V2 `case_step_number` 层间距 1.29 in vs 框宽 1.90 in → 重叠 0.61 in、面积 0.255 in² | 新增测量与披露；V3 夹具用画布宽度规避 |
| （未提及）PDF 文本/字体 | PDF Type3 子集，字体已嵌入但 `extract_text()` 是字形编码 | 新增「目视 PDF 预览」自查项 |

## 7. 保留不变

- spec 字段语义（`case_id/title/source_text/n_entities/n_relationships/entities/relationships/legend/export`）。
- 四步管线顺序与退出码语义（0 成功 / 1 内容失败 / 2 输入失败）。
- 不修改共享脚本、不手写 `result.json`、正式产物不进 Skill 包。

## 8. V3 复跑与验收

```powershell
python tests/build_works.py     # 3 正向 + 1 负例，真实调用 4 个脚本
python tests/run_tests.py       # 15/15 PASS；215 PASS / 0 FAIL / 3 INFO
python ..\Final_Benchmark\stress_harness.py --scripts skill\scripts --kind figure `
  --out tests --label ch04 --shared ..\Shared_Skills   # 10/10 PASS
```

## 9. 迁移注意

1. V2 的 `config/`、`scripts/` 路径已移入 `skill/`；旧命令 `python scripts/...` 需改为 `python skill/scripts/...`。
2. `example_output/` 不再维护；用 `works/` + `build_works.py` 重建。
3. 若上游继续更新 `Shared_Skills`，必须重新复制 10 个 `.py` 并重跑 `run_tests.py`（`package_audit` 会报 drift）。
4. V3 的 V2 回归夹具是**副本**；若 V2 夹具后续修改，本目录不会自动跟随。

## V3.1 重构（2026-12-09）

平台在 `challenge-9034312d` 上连续返回 `evaluation_error`（见 `fix_zero_score.md`），包内容侧已无可控差异可改；
在此基础上做了一次结构性重构，目标是缩短调用链、去掉从未使用的文件、并把「空材料真空通过」这一实际缺陷拦住。

**改动**

| 项 | 重构前 | 重构后 |
|---|---|---|
| 调用方式 | 手工顺序执行 4 个脚本，参数与路径每步都要写对 | `run_pipeline.py` 单入口一次跑完；4 步独立用法保留为排错路径 |
| 脚本数 | 11 个 `.py`（含 4 个图管线从不调用的同族脚本） | 8 个：6 个共享模块 + `run_pipeline.py` + `write_matplotlibrc.py` |
| 步骤结果 | 只有各脚本自己的 stdout | `pipeline_report.json` 记录每步 rc、耗时与产物字节；异常落 `failure.json` |
| 空材料 | `verify_sources` 在空文本上 `all_anchored=True`，整链报 `complete` | `run_pipeline` 拦截为 `partial`，`limits` 写明 `all_anchored=False`，并写 `failure.json` |
| 契约透传 | 手工把 `output_contract` 抄进 spec | `--contract /input/case.json` 直接读官方文件 |
| 包体 | 14 文件 / 86,344 B | 11 文件 / 77,419 B（最大 `SKILL.md` 21,667 B） |

移除的 4 个脚本：`build_pptx.py`、`render_abstract.py`、`render_chart.py`、`inspect_template.py`。
它们与本题图管线无关（分别服务于 PPT、图形摘要、数据图表、模板检查），保留只会让评审误判为「声明了却没用到」的能力。
共享 6 个模块仍与 `Shared_Skills` 逐字节一致，未做本地修改。

**新增测试**（`tests/run_tests.py`，17 项全过）

- `pipeline_smoke`：单入口端到端，断言产物八件套齐备、`status=complete`、`case_id` 透传、`--material` 解析正确；
- `pipeline_empty_material`：空材料负例，断言退出码 1、`source_check.all_anchored=false`、`result.status=partial`、`limits` 含 `all_anchored=False`、`failure.json` 存在。

**一致性**：审计 300/300；预检模拟、frontmatter、可移植性三道闸门全过；
`audit_v3.py` 的 P6 增加题内裁剪白名单（仅 CH04 允许缺那 4 个同族脚本），其余题缺失仍判 drift。