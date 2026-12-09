# V3 最终测试报告 — 论文转学术 PPT（ppt-c7b80f0d）

- 报告日期：2026-12-09
- 题目：论文转学术 PPT / From Research Paper to Academic Presentation
- 交付目录：`Bohrium_Final_Submission/Challenge_06/`
- 运行环境：Windows 10 x64；Python 3.11.9；PyMuPDF 2.0.0；python-pptx 1.0.2；matplotlib 3.8.2；**无 LibreOffice/soffice**
- 运行方式：全部命令真实执行；`works/run_works.py`、`tests/run_tests.py`、`Final_Benchmark/stress_harness.py` 均有落盘输出
- 状态：**已完成作品 / 已通过本地验收 / 未提交**（官方隐藏案例、`output_contract` 字段、截止时间未公开；未声称已提交或已获分数）

## 1. 结论摘要

| 项目 | 结果 | 证据文件 |
| --- | --- | --- |
| works 正向案例 | 3/3 `complete`，四步退出码 0/0/0/0 | `works/works_manifest.json`、各 `works/case_*/run.log` |
| works 负向案例 | 1/1 `partial`，verify=1、validate=1、`limits` 写明原因 | `works/case_negative/output/result.json` |
| 页级来源定位 | 正向 16 条 source 全部解析到"该行真实所在页"；负例的 UNSPECIFIED 与不存在的 Fig. 9Z 被拦截 | `works_manifest.json.locator` |
| V3 集成测试 | 11/11 测试组、107/107 断言通过，退出 0 | `tests/test_v3_output.txt` |
| 跨题压力测试 | 9/9 通过，退出 0 | `tests/stress_output.txt`、`tests/stress_ch06.json` |
| 上传包约束 | 16 个文件、95,799 B（约 93.6 KiB）、最大 23,146 B、16/16 UTF-8、0 symlink | 本报告第 6 节实测 |
| 平台工具 | 本地无 `office-renderer`/`pdf-render-tool`/`pdf-text-tool`/`ocr-tool`/`font-discovery`；`renderer_available=false` | `works/env_probe.json`、各 `output/render_note.json` |
| 真实渲染预览 | **未生成**（本地无渲染器）；平台应改用 `office-renderer` | `skill/references/tool_adapters.md` |
| 模板母版适配 | **未实现**：`build_pptx.py` 用空白版式 + 文本框，不继承给定模板 | `skill/SKILL.md` 已知限制 |
| Harbor 实跑 | **未验证**（本地无 Harbor 容器） | — |

## 2. works/ 逐案例实测

所有论文都是 `run_works.py` 用 PyMuPDF 现场生成的**合成示例**（数值为编造，
用于验证管线），不是真实论文，也不是官方固定案例。链路是真实的：
`make PDF → extract_pdf → paper.json → source_material.txt → verify_sources →
build_pptx → validate_outputs --kind pptx → assemble_result`。

### 2.1 case_photocat（正向，BiVO4/WO3 光阳极）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| extract_pdf | 0，5 页文本 | 0，`n_pages=5`，22 行材料 | 0 |
| verify_sources | 0，`all_anchored=true` | 0，`n_checked=5`，`n_problems=0` | 0 |
| build_pptx | 0，封面 + 5 内容页 | 0，6 页；43,592 B | 0 |
| validate_outputs --kind pptx | 0，5 项全过 | 0，`all_pass=true`（11 个文本块） | 0 |
| assemble_result | 0，`status=complete` | 0，`case_id=ch06_case_photocat_v3` | 0 |

页级定位：5/5 条 `[Page N]` 与原文行所在页一致，5/5 含 `Fig`/`Table` 号。
内容主线：电荷复合瓶颈 → 异质结制备 → 3.6 mA/cm2（2.1 倍）→ 直接 Z-scheme →
92% 保持率但 O2 法拉第效率仅 78%。结论：**通过**。

### 2.2 case_cathode（正向，NCM811 高电压衰减）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| extract_pdf | 0，6 页 | 0，6 页，24 行材料 | 0 |
| verify_sources | 0 | 0，`n_checked=6`，`n_problems=0` | 0 |
| build_pptx | 0 | 0，7 页；45,762 B | 0 |
| validate_outputs | 0 | 0，5 项全过 | 0 |
| assemble_result | 0，`complete` | 0 | 0 |

页级定位：6/6 页一致；5/6 含图/表号（问题页只引用正文句，未硬凑图号）。
主线：4.3 V 以上容量衰减 → 氧流失/表层重构假设 → 软包循环条件 → 71% 保持率 →
38→146 ohm 与 4 nm 岩盐层 → Al2O3 包覆 84% 但单批次限制。结论：**通过**。

### 2.3 case_mycorrhiza（正向，氮沉降与土壤碳）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| extract_pdf | 0，5 页 | 0，5 页，21 行材料 | 0 |
| verify_sources | 0 | 0，`n_checked=5`，`n_problems=0` | 0 |
| build_pptx | 0 | 0，6 页；43,469 B | 0 |
| validate_outputs | 0 | 0，5 项全过 | 0 |
| assemble_result | 0，`complete` | 0 | 0 |

页级定位：5/5 页一致；4/5 含图/表号。主线：争议 → 假设链（氮→菌丝→矿物结合碳）
→ 24 样地/18 个月 → −34% 与 −18% → 41% 贡献但因果未证。结论：**通过**。

### 2.4 case_negative（负向）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| verify_sources | 1，报告未锚定 | 1，`n_problems=2`：`missing/UNSPECIFIED source` + `source not found in material` | 1 |
| build_pptx | 0（仍产出 deck 供人工检查） | 0，5 页 | 0 |
| validate_outputs | 1，`all_pass=false` | 1，失败项 `no UNSPECIFIED slide source`（measured=1） | 1 |
| assemble_result | 0，`status=partial` | 0，`limits="status is partial: all_pass=False, all_anchored=False"` | 0 |

负例故意包含：`source=UNSPECIFIED`、引用不存在的 `Fig. 9Z`、以及编造数字
`4.8 mA/cm2`。前两者被脚本拦截；**编造数字未被机械拦截**——`verify_sources`
只对 `panels[].points` 做数字锚定，不检查 slides 的 bullets（见第 8 节）。
结论：**通过（按预期失败并如实记录）**。

## 3. tests/ 逐项实测

| # | 测试组 | 断言 | 预期 | 实际 | 结论 |
| --- | --- | --- | --- | --- | --- |
| 1 | `extract_pdf_real_chain` | 14 | 两个 PDF 抽取成功、页数/字段/关键词/材料行前缀正确 | 全部成立（zeolite 4 页、exoplanet 4 页） | 通过 |
| 2 | `positive_t_zeolite` | 17 | 四步 0、complete、6 交付物、5 页定位全对、标题进 pptx | 全部成立 | 通过 |
| 3 | `positive_t_exoplanet` | 17 | 同上，4 内容页 | 全部成立 | 通过 |
| 4 | `v2_regression_positive` | 9 | V2 的 `case_paper`（5 页）与 `case_complex`（8 页）仍 complete | 6 页 / 9 页，indexes 2..6 | 通过 |
| 5 | `v2_regression_failure_semantics` | 6 | V2 空 slides→build 2；UNSPECIFIED→verify 1、validate 1、partial | 全部成立 | 通过 |
| 6 | `malformed_json` | 12 | 四个脚本均退 2、无 traceback、有 ERROR | 4×3 全部成立 | 通过 |
| 7 | `incomplete_empty_slides` | 5 | build 2、报 `slides is empty`、不产 deck、validate 1 | 全部成立 | 通过 |
| 8 | `corrupted_artifacts` | 6 | 截断 pptx（中段/非 zip）→validate 1；evidence 页数篡改→对应检查失败 | 全部成立 | 通过 |
| 9 | `multi_task_sequential` | 13 | 3 案例顺序 + 同进程 3 次 build，case_id/标题不串 | 全部成立 | 通过 |
| 10 | `source_page_locator` | 5 | 页码必须指向真实页；改错 `[Page 3]` → verify 1 | 全部成立（实际页=[2]） | 通过 |
| 11 | `package_integrity` | 3 | 10 个脚本、与 `shared_hashes.json` 逐字节一致 | 10/10 一致 | 通过 |

合计：**11/11 测试组、107/107 断言通过，`run_tests.py` 退出码 0**。
原始输出：`tests/test_v3_output.txt`（UTF-8 JSON，含每条断言明细）。

## 4. 跨题压力测试（独立测试工程角色）

命令（真实执行）：

```bash
python .../Bohrium_Final_Submission/Final_Benchmark/stress_harness.py \
  --scripts .../Challenge_06/skill/scripts --kind pptx \
  --out .../Challenge_06/tests --label ch06 \
  --shared .../Bohrium_Final_Submission/Shared_Skills
```

结果：**9/9 PASS，退出码 0**（`tests/stress_output.txt`、`tests/stress_ch06.json`）。

| 套件 | 结果 | 细节 |
| --- | --- | --- |
| basic/pptx_standard（5 页） | PASS | rc=0，1.73s |
| basic/pptx_long（40 页） | PASS | rc=0，1.67s |
| basic/pptx_crossdomain（6 页 CJK 标题） | PASS | rc=0，1.64s |
| basic/pptx_incomplete（`slides=[]`） | PASS | rc=2，`spec.slides is empty` |
| malformed（非法 JSON） | PASS | rc=2，无 traceback |
| incomplete/missing_file | PASS | rc=2，无 traceback |
| corrupted（截断 pptx） | PASS | validate rc=1，`all_pass=False` |
| multi（3 次顺序） | PASS | multi0→multi0、multi1→multi1、multi2→multi2 |
| drift（对比 Shared_Skills） | PASS | 10 个 `.py` 全部 identical |

注：drift 依赖运行时刻的 `Shared_Skills` 快照；本次运行前后哈希一致
（`tests/shared_hashes.json`）。

## 5. V2 回归与 V3 新增（摘要，详见 `changelog_v2_v3.md`）

**V2 回归**：直接使用 V2 的 `case_paper.json` / `case_complex.json` /
`case_bad.json` / `case_bad_source.json` 与 V2 抽取的 `sample_paper.json` 作为
输入，V3 脚本仍给出 6 页/9 页 complete，失败语义（空 slides→2、UNSPECIFIED→
1/1/partial）不变。

**V3 新增**：

- SKILL.md 重写为 10 步 Workflow，补平台工具适配（`pdf-text-tool`/`ocr-tool`/
  `office-renderer`/`pdf-render-tool`/`font-discovery`）、`render_note.json` 渲染
  记录、synthetic 最小示例、包体/预算硬约束。
- 3 个全新主题的 works（光催化、电池正极、菌根碳循环）+ 1 个负例；全部由
  PyMuPDF 现场生成 PDF 后走真实抽取链路。
- 测试增加：损坏 pptx（两种截断）、evidence 篡改、同进程 3 次 build、
  页码解析检查（改错页码必须被 verify 拒绝）。
- `works/env_probe.json` 与每案例 `output/render_note.json` 如实记录
  `renderer_available=false`。

## 6. 上传包（skill/）实测

| 约束（task.md L86） | 要求 | 实测 | 结论 |
| --- | --- | --- | --- |
| 文件数 | ≤50 | 16（SKILL.md、SUBMISSION.md、10 .py、3 references、GITHUB_URL.txt） | 通过 |
| 单文件 | ≤500KB | 最大 `SKILL.md` 23,146 B | 通过 |
| 合计 | ≤2MB | 95,799 B（约 93.6 KiB） | 通过 |
| 编码 | UTF-8 文本 | 16/16 严格 UTF-8 解码通过 | 通过 |
| symlink | 无 | 0 个 | 通过 |
| 正式产物 | 不入包 | `skill/` 内无 pptx/PDF/result.json/works 产物 | 通过 |

清单：`SKILL.md`、`SUBMISSION.md`、`GITHUB_URL.txt`、
`references/{interface,tool_adapters,environment}.md`、
`scripts/` 10 个 `.py`（与 `Shared_Skills` 逐字节一致，哈希见
`tests/shared_hashes.json`）。

### 6.1 交付文件清单

| 位置 | 文件数 | 字节数 | 关键内容 |
| --- | --- | --- | --- |
| `skill/` | 16 | 95,799 | SKILL.md、SUBMISSION.md、10 脚本、3 references、GITHUB_URL.txt |
| `works/` | 65 | 302,156 | 4 案例（input 6–7 件 + output 7 件 + run.log）+ run_works.py、manifest、README、env_probe、stdout |
| `tests/` | 16 | 66,680 | run_tests.py、fixtures（11 个 JSON）、shared_hashes.json、test_v3_output.txt、stress_output.txt、stress_ch06.json |
| 根目录 | 4 | 见文件 | final_report.md、official_checklist.md、quality_assessment.md、changelog_v2_v3.md |

`works/` 与 `tests/` 不进入上传包；上传包只含 `skill/` 的 16 个文本文件。

## 7. 实现边界（如实声明）

1. **主线提取不是脚本自动完成的**：`extract_pdf.py` 只做逐页文本/字符数/图片
   计数；"论文 → 主线 → 页级主张"由 SKILL.md 的规则 + 模型完成。本报告的
   works/tests 中，`slidespec.json` 是作者按该规则写出的（相当于模型输出），
   脚本只验证其来源可锚定、页码可解析。
2. **图号语义不被脚本识别**：`paper.json` 只有图片计数，没有图注/图号；
   `source` 里的 `Fig X`/`Table Y` 由模型抄录；`verify_sources` 只检查整条
   source 字符串是否出现在材料中（因此错误的页码前缀会被发现，错误的图号
   语义不会）。
3. **slides 的数字不被机械检查**：`verify_sources` 的数字锚定只覆盖
   `panels[].points`；负例中编造的 `4.8 mA/cm2` 未被拦截，是已知缺口。
4. **模板母版未适配**：`build_pptx.py` 用空白版式；若官方案例要求套用给定
   master/layout/占位符，本 Skill 只能先 `inspect_template.py` 查看结构，
   然后由模型用文本框排布，不能声称"已套用模板"。
5. **无真实渲染**：本地没有 `office-renderer`/soffice，`preflight` 只证明文件
   结构可打开，不证明不溢出/字体不丢；`renderer_available=false` 是事实记录。

## 8. 未验证 / 无法验证

1. **Harbor 实跑**：未在官方 Linux 容器内执行；`/input`、`/app/work`、
   `/app/output`、依赖与字体均未在容器验证。
2. **官方隐藏案例**：3 个固定案例内容未知；本报告的 3 个正向案例是自编合成
   论文，不能代表隐藏案例得分。
3. **output_contract**：官方字段未公开，`result.json` 仅原样透传 `case.json`
   中实际存在的键。
4. **平台工具**：`pdf-text-tool`、`ocr-tool`、`office-renderer`、
   `pdf-render-tool`、`font-discovery` 本地均不存在，调用参数与返回值未验证。
5. **真实论文 PDF**：只测了 PyMuPDF 生成的单栏、短行、纯 ASCII PDF；双栏、
   图注、公式、表格、中文论文未验证。
6. **GitHub 链接**：`skill/GITHUB_URL.txt` 第一行为 `TBD`，未编造 URL。
7. **64 请求 / 900 秒预算**：本地脚本运行不消耗模型请求，未做真实模型调用
   预算实测。

## 9. 状态标记

- 已完成作品：**是**（`skill/` + `works/` + `tests/` + 四份报告）
- 已通过验收（本地）：**是**（works 4/4、tests 11/11、stress 9/9）
- 已提交：**否**
- 已获分数：**否**（无官方评分数据，未虚构）

---

## 补充（最终审核阶段，晚于上文）

上文「未渲染 / renderer_available=false」为 V3 交付时的状态。最终审核发现本机可用 Microsoft PowerPoint COM 16.0，已用 skill/tools/render_preview.ps1 对 works 全部 deck 做**真实渲染**，产出 presentation.pdf + preview/slide-NN.png + ender_check.json。

结果见 Final_Benchmark/preview_render.md：本题全部案例退出码 0、PDF 与 PNG 页数一致、中文无缺字。

仍未验证：Harbor 平台运行期的 office-renderer 渲染一致性（字体替换、母版替换）。
