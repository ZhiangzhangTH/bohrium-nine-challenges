# CH08 学术汇报内容组织 — V3 最终交付报告

- 赛题：`challenge-20870c35`（学术汇报：组织页面，也保留证据映射）
- 版本：V3（2026-12-09）
- **状态：已完成作品 / 已通过验收（本地） / 未提交**
- 未提交原因：官方 3 个固定案例与隐藏 `/input/case.json` 未公开；本机没有可公开的 GitHub 仓库地址，故**未生成 `GITHUB_URL.txt`**（不编造链接，该项按 0 分计）。本地验收基于 `works/` 的 4 个自建案例与 `tests/run_tests.py` 的 108 项断言。

---

## 1. 交付物一览

| 目录/文件 | 内容 | 说明 |
|---|---|---|
| `skill/SKILL.md` | 26,301 B | 含 `## Workflow` / `## Validation` / `## Failure modes` / `## Hard constraints` / `## Budget`，以及平台工具适配与最小调用示例 |
| `skill/scripts/*.py` | 10 个，58,798 B | 与 `Shared_Skills/` **逐字节一致**（SHA256 逐个比对，测试 L 断言） |
| `works/` | 4 个案例 + 共享源材料/构建日志，51 个文件 | 3 正向 + 1 负例；每案含要求的 6 个文件 + `spec.json`、`page_map.json`、`speaker_notes.md`、`render.json`、`manifest.json` |
| `tests/` | 新夹具 4 个、V2 回归 7 个、`run_tests.py`、`build_works.py`、`test_v3_output.txt`、`stress_output.txt`、`stress_ch08.json` | 真实运行日志 |
| 根目录 4 份报告 | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md` | 本文件为其中之一 |

方案一句话：**先把“对谁、用多久、讲哪几句”写进 `brief`，再逐页写唯一主张/证据强度/问答口径，最后由共享脚本确定性生成 PPTX、来源锚定、机械预检与 `result.json`。**

---

## 2. Workflow（9 步，SKILL.md 的可执行版本）

| 步 | 动作 | 产物 |
|---|---|---|
| 1 | 读材料 + 锁定 `goal/audience/duration/pages`；页预算 `2 ≤ pages ≤ ceil(duration/3)` | `brief`、`source_material.txt` |
| 2 | 按听众选叙事顺序（组会/答辩/评审/合作方四套） | `narrative` |
| 3 | 每页写唯一主张 + 证据强度 + 问答口径到 notes | `slides[]` |
| 4 | 写 `slidespec.json`，逐数回查（补 `verify_sources` 不查 slides 数字的盲区） | `slidespec.json` |
| 5 | `verify_sources.py` | `source_check.json` |
| 6 | `build_pptx.py` | `presentation.pptx`、`evidence.json`、`slides_text.txt` |
| 7 | `validate_outputs.py --kind pptx` | `preflight.json` |
| 8 | `assemble_result.py --contract` | `result.json`（禁止手写） |
| 9 | 平台 `office-renderer` 渲染 + `render.json` / `manifest.json` / `page_map.json` 记录 | 预览与版本记录 |

叙事与听众定位由 **SKILL.md 规则 + 模型**完成；脚本只做结构化生成、锚定、预检与装配，不做语义理解。

---

## 3. works 实测（全部真实运行）

**主题（与 V2 不同）**：V2 是“心衰 30 天再入院风险模型”的合成临床材料；V3 换成 **GNoME 机器学习材料发现**（Merchant et al., *Nature* 624, 80–85, 2023, DOI `10.1038/s41586-023-06735-9`）。`source_material.txt` 是该文摘要/正文/图注的**逐字英文摘录**（30 条，带 `[S##]` 定位号），中文仅为节标题。案例本身是本地演示配置，不是官方隐藏案例。

| 案例 | 听众 | 时长/页数 | 页预算 | verify | build | validate | assemble | status |
|---|---|---|---|---|---|---|---|---|
| `case_ml_group` | 机器学习/计算方法组会 | 20 min / 6 页 | 6 ≤ ceil(20/3)=7 | 0（6/6 锚定） | 0 | 0（5/5） | 0 | `complete` |
| `case_materials_exp` | 材料合成/表征合作者 | 15 min / 5 页 | 5 ≤ 5 | 0（5/5） | 0 | 0（5/5） | 0 | `complete` |
| `case_review_board` | 交叉学科评审/基金 | 12 min / 4 页 | 4 ≤ 4 | 0（4/4） | 0 | 0（5/5） | 0 | `complete` |
| `case_negative_unsourced` | 项目管理/产业合作（负例） | 15 min / 4 页 | 4 ≤ 5 | **1（2 problems）** | 0 | 0（5/5） | 0 | **`partial`** |

产物体积与数字锚定：

| 案例 | pptx | 总页数（含标题） | 页内数字 token | 数字全部可回查 | 结果文件 |
|---|---|---|---|---|---|
| `case_ml_group` | 49,461 B | 7 | 34 | 是 | 2,250 B |
| `case_materials_exp` | 46,350 B | 6 | 23 | 是 | 2,284 B |
| `case_review_board` | 43,406 B | 5 | 18 | 是 | 2,249 B |
| `case_negative_unsourced` | 42,559 B | 5 | 10（含 2 处 1,200） | **否** | 2,920 B |

正向 3 案共 **15 个页面来源全部逐字锚定**、**75 个页内数字全部能在材料中逐字找到**；每案另有 `page_map.json` 把 claim→证据强度→source→Q&A 数逐页列出，`speaker_notes.md` 保存完整备注，`manifest.json` 记录全部文件字节数与 sha256。

### 负例如何失败（不是“跑挂了”，而是被正确拦截）

`case_negative_unsourced` 的第 2、4 页把“736 个独立实验匹配”夸大成“1,200 个候选已合成”，并把 source 写成材料中不存在的 `§4 实验验证：1,200 个候选已合成` / `§6 产业化建议`：

- `verify_sources.py` rc=1，`source_check.json` 精确报出 2 条 `group=slides, problem="source not found in material"`；
- deck 仍被生成用于诊断，`preflight.json` 机械项 5/5 通过；
- `assemble_result.py` 依据 `all_anchored=false` 装配为 `status=partial`，`limits="status is partial: all_pass=True, all_anchored=False"`；
- `tests/run_tests.py` 另用页内数字回查抓到两处 `1,200`（这条检查脚本本身不做，见 §9）。

---

## 4. 同一材料、两种听众：差异如何落地

| 维度 | `case_ml_group`（计算方法组） | `case_materials_exp`（材料实验组） |
|---|---|---|
| 目标 | 为什么有效、能否复现、可借鉴什么 | 哪些条目值得跟进、验证到哪一步、如何合作 |
| 叙事 | 问题→方法飞轮→规模→验证→外溢→结论 | 交付物→验证→可筛选清单→风险→合作建议 |
| 首页主张 | “ML 此前无法可靠预测凸包稳定性” | “交付物是 421,000 个稳定晶体和可筛选清单” |
| 术语密度（实测） | ML 术语 19 / 实验术语 13 | ML 术语 1 / 实验术语 41 |
| 问答 | 算力成本、复现门槛、OOD 泛化 | 有没有 CIF、736 是不是成功率、先做多少批 |
| 结论强度 | 中（综合判断 + open problems） | 弱（最后一页是合作建议） |

测试 I 断言：两版标题零重合、audience/duration 不同、无页面复用对方 notes、每页 ≥2 组 Q&A；术语密度方向正确（19>1，41>13）。

---

## 5. 质量闸门（机械 vs 规则）

| 闸门 | 由谁执行 | 本次实测 |
|---|---|---|
| 来源逐字锚定 | `verify_sources.py` | 正向 15/15；负例精确报 2 条 |
| PPTX 可编辑/可打开 | `validate_outputs.py` | 4/4 案 5/5 |
| 页数一致 | 同上 | 4/4 案 evidence 页数 = slides+1 |
| 无 UNSPECIFIED source | 同上 | 4/4 案 |
| 结果装配 | `assemble_result.py` | 3 complete + 1 partial，无手写 |
| 页数服从时长 | SKILL 规则 + `run_tests.py` | 4/4 合规；9 min/5 页夹具被判违规 |
| 页内数字锚定 | 人工 + `run_tests.py` | 75 个正向数字全过；`1,200` 被抓 |
| 标题是主张 | 规则 + 测试 | 15/15 正向页面通过 |
| notes 三件套 + ≥2 Q&A | 规则 + 测试 | 19/19 页面（含负例）通过 |
| 渲染/模板 | `render.json` / `manifest.json` | 未渲染，如实 `false/null` |

---

## 6. 自动化测试（`tests/run_tests.py`）

- 结果：**108/108 checks PASS，OVERALL PASS，rc=0**，日志 `tests/test_v3_output.txt`。
- 覆盖：
  - **A. V2 回归**：5 个 V2 正向夹具在 V3 脚本上四步 rc=0、status=complete、页数一致；
  - **B. V2 负例回归**：空 slides → build rc=2；坏来源 → verify rc=1；
  - **C. V3 正向**：3 案重跑；来源/预检/装配/page_map/页预算/标题/notes/数字逐项断言；
  - **D. 非法 JSON**：build 与 verify 均 rc=2、无 traceback、不产文件；
  - **E. 不完整输入**：`slides=[]` → rc=2，错误信息含 "empty"；
  - **F. 损坏产物**：截断 pptx → validate rc=1、`all_pass=false`、assemble 仍 rc=0 但 `status=partial` 且写明 limits；
  - **G. 多任务连续**：3 案顺序跑 case_id 不串、3 个 deck 字节不同；同进程 3 次 `build()` 无状态泄漏；
  - **H. 页数服从时长**：4 案合规；9 min/5 页夹具被规则拒绝（并如实记录共享脚本不拦）；
  - **I. 听众差异**：术语密度、标题、notes、Q&A 四类断言；
  - **J. 数字锚定**：正向 75 个 token；`source` 锚定但数字被改写的夹具被测试侧拦截；
  - **K. 负例**：rc=1、2 problems、partial、limits、`failure.json` 与重跑一致；
  - **L. 包体**：10 个脚本逐字节一致；`skill/` 无正式产物；11 文件 / 85,099 B / 最大 26,301 B；
  - **M. 渲染诚实性**：4 案均无 PDF/PNG 声明；
  - **N. 备注覆盖**：读真实 pptx，19 个内容页 notes 全部含三件套。

## 7. 压力测试（`Final_Benchmark/stress_harness.py`）

命令、原始输出见 `tests/stress_output.txt`，结构化结果见 `tests/stress_ch08.json`：

```
PASS [basic]     pptx_standard / pptx_long (40 页) / pptx_crossdomain
PASS [incomplete] pptx_incomplete (slides=[]) rc=2
PASS [malformed]  rc=2, no traceback
PASS [incomplete] missing_file rc=2
PASS [corrupted]  truncate pptx -> validate rc=1, all_pass=False
PASS [multi]      multi0/1/2 -> 各自 case_id
PASS [drift]      vs_shared: identical
SUMMARY ch08 (pptx): 9/9
```

## 8. 包体与运行预算

- Skill 包体：**11 个文件 / 85,099 B（83.1 KB）**；最大 `SKILL.md` 26,301 B；10 个脚本合计 58,798 B。低于 50 文件、500 KB/文件、2 MB 总额限。
- 运行：单案例 4 个脚本约 9–11 s（3 次重复平均 10.7 s，主要是 4 个 Python 进程与 matplotlib 导入）；4 案例约 43 s；远低于 900 s。
- 依赖：Python 3.11.9、python-pptx 1.0.2、matplotlib 3.8.2；无网络、无 GPU、无生图模型。

## 9. 诚实限制（必须与结论一起读）

1. **未渲染**：本机无 `soffice` / LibreOffice / office-renderer，`presentation.pptx` 未转 PDF/PNG；`evidence.json.renderer_available=false`、`render.json.pdf/png=null`，未声称已渲染。字体、配色、母版、溢出均**未验证**。
2. **模板未套用**：`build_pptx.py` 使用 python-pptx 空白版式；若官方 case 提供母版/模板，本 Skill 只能先 `inspect_template.py` 记录结构，再二次套用，不能自动继承母版。`template_applied` 未声称 true。
3. **共享脚本的两个盲区已如实记录**：（a）页数服从时长不是脚本闸门，靠 SKILL 规则 + 测试；（b）`verify_sources.py` 的数字锚定只遍历 `panels`，**不检查 slides 的 bullets/notes**，因此页内数字靠人工回查 + 测试侧 `unanchored_numbers`。负例中 `1,200` 正是被测试侧抓到，而非 verify 脚本。
4. **无基础 Agent 对照**：没有官方隐藏案例，也没有运行“无 Skill 的基础 Agent”，因此无法给出真实的质量/效率增益数字；本报告只报告本 Skill 的绝对表现。
5. **官方案例未运行**：官方 3 个固定案例的输入、白板、评分均未公开；`works/` 是本地演示案例（源材料是真实论文的逐字摘录，案例配置由本 Skill 自建），不冒充官方答案。
6. **源材料为摘录**：`source_material.txt` 只覆盖本文摘要/正文/图注的 30 条句子；未读到的补充材料、补充表不在证据范围内。
7. **`result.json.files` 不完整**：共享装配器只枚举固定文件名，未包含 `slides_text.txt` / `speaker_notes.md` / `render.json` / `page_map.json`；用 `manifest.json` 作为完整台账补足，未手改 `result.json`。
8. **未提交 / 无 GITHUB_URL**：未生成 `GITHUB_URL.txt`，GitHub 附加分按 0 计。

## 10. 复现命令

```powershell
cd <Challenge_08>
python tests/build_works.py        # 重建 works/（4 案例 + 日志），rc=0
python tests/run_tests.py          # 108 项断言，写 tests/test_v3_output.txt，rc=0
python ..\Final_Benchmark\stress_harness.py --scripts skill\scripts --kind pptx `
    --out tests --label ch08 --shared ..\Shared_Skills
```

## 11. 文件清单（关键）

```
Challenge_08/
├─ skill/SKILL.md
├─ skill/scripts/{assemble_result,build_pptx,extract_pdf,fig_common,inspect_template,
│                 render_abstract,render_chart,render_schematic,validate_outputs,verify_sources}.py
├─ works/source_material.txt · build_log.txt
├─ works/case_ml_group/{spec.json,source_material.txt,presentation.pptx,evidence.json,
│                       slides_text.txt,preflight.json,source_check.json,result.json,
│                       page_map.json,speaker_notes.md,render.json,manifest.json}
├─ works/case_materials_exp/…（同上 12 件）
├─ works/case_review_board/…（同上 12 件）
├─ works/case_negative_unsourced/…（同上 + failure.json）
├─ tests/fixtures/{case_bad_json,case_empty_slides,case_over_budget,case_number_drift,case_missing_notes}.json
├─ tests/regression_v2/{5 正向,2 负例}.json + materials/source_material.txt
├─ tests/{run_tests.py,build_works.py,test_v3_output.txt,stress_output.txt,stress_ch08.json}
├─ tests/synthetic_demo/（SKILL 最小示例，示例（synthetic））
└─ final_report.md · official_checklist.md · quality_assessment.md · changelog_v2_v3.md
```

---

## 补充（最终审核阶段，晚于上文）

上文「未渲染 / renderer_available=false」为 V3 交付时的状态。最终审核发现本机可用 Microsoft PowerPoint COM 16.0，已用 skill/tools/render_preview.ps1 对 works 全部 deck 做**真实渲染**，产出 presentation.pdf + preview/slide-NN.png + ender_check.json。

结果见 Final_Benchmark/preview_render.md：本题全部案例退出码 0、PDF 与 PNG 页数一致、中文无缺字。

仍未验证：Harbor 平台运行期的 office-renderer 渲染一致性（字体替换、母版替换）。
