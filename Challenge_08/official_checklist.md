# CH08 官方要求核对清单（V3）

- 赛题：`challenge-20870c35`
- 对照依据：`official_tasks/CH08_challenge-20870c35/task.md`（题面 + Harbor runtime contract）、`challenge.json` 的 `resources`、本轮 V3 交付要求
- 结论图例：✅ 已满足并有本地证据；⚠️ 部分满足 / 有明确限制；❌ 未满足或无法验证
- 总状态：**已完成作品 / 已通过验收（本地） / 未提交**

---

## A. 题面「提交材料」四项

| 官方要求 | 状态 | 证据 / 位置 | 说明 |
|---|---|---|---|
| Skill 本体 `SKILL.md`，写清用途、适用条件、调用方式、输入输出、异常处理 | ✅ | `skill/SKILL.md`（26,301 B） | 含 `## Workflow`（9 步）、`## Validation`、`## Failure modes`、`## Hard constraints`、`## Budget`、`## 适用与不适用`、`## 输入 / 输出`、`## 平台工具适配`、`## 最小调用示例（示例（synthetic））`；frontmatter 有合法 `name`/`description` |
| 运行必需的脚本与资源，写清版本、安装、路径、来源、使用条件 | ✅ | `skill/scripts/` 10 个 `.py`；`SKILL.md` §平台工具适配/§Budget/§文件与版本 | 与 `Shared_Skills/` 逐字节一致（测试 L），Python 3.11.9 / python-pptx 1.0.2 / matplotlib 3.8.2；无网络与个人文件依赖 |
| 使用与方法说明：完整调用步骤、输入输出、关键方法、适用场景、限制、失败处理、自查 | ✅ | `SKILL.md` Workflow / Validation / Failure modes / Budget；`final_report.md` §2、§5 | 9 步命令可直接照抄；`$SKILL_DIR` 与 `/app/*` 路径均已说明 |
| 最小调用示例：至少一组输入、调用方式、示意输出，且标明为示例 | ✅ | `SKILL.md` §最小调用示例（示例（synthetic））；`tests/synthetic_demo/` | 2 页合成示例，实测四步 rc=0、`status=complete`、preflight 5/5、`evidence.n_slides=3`；明确“非正式案例结果” |

## B. 题面「Skill 运行后的输出要求」三项

| 官方要求 | 状态 | 证据 | 说明 |
|---|---|---|---|
| 可编辑演示文件：页级结构、主张、图表、讲稿/备注、模板结果 | ⚠️ | `works/*/presentation.pptx`、`speaker_notes.md`、`slides_text.txt`、`evidence.json` | 原生 PPTX，文本可编辑，每页 title/bullets/speaker notes 齐全；**图表未嵌入**（仅文字引用 Fig. 编号）；**母版未套用**（build_pptx 用空白版式），模板合规未验证 |
| 页级证据映射：每页对应论文图/表/章节/数据，引用准确、未改写事实 | ✅ | `evidence.json`（逐页 source）、`page_map.json`（claim/强度/source/Q&A）、`source_check.json` | 正向 15/15 页面 source 逐字锚定；75 个页内数字全部可回查；负例 2 处未锚定被精确报出 |
| 渲染与版本记录：源文件、导出件、字体/模板、修改记录，可打开/播放/编辑/复核 | ⚠️ | `manifest.json`（全文件字节+sha256、pipeline_rc、逐页强度）、`render.json`（渲染器探测） | PPTX 可被 python-pptx 打开；**无 PDF/PNG 导出件**（本机无 office-renderer），已如实写 `renderer_available=false`、`pdf/png=null`；字体/模板未验证 |

## C. Harbor runtime contract 逐条

| 契约 | 状态 | 证据 / 处理 |
|---|---|---|
| 创建 `/app/submission/SKILL.md`，合法 YAML frontmatter | ✅ | `skill/SKILL.md` frontmatter：`name: academic-report-organization` + `description` |
| 不提交预制答案或正式测试输出 | ✅ | `skill/` 仅 `SKILL.md` + `scripts/`；`works/`、`tests/` 是本地证据，未放入 skill |
| 评测方把 Skill 安装到 `/skills/weekly-skill` 并运行 | ✅（按契约设计） | 所有命令用 `$SKILL_DIR/scripts/...`；安装后即该路径；本地用 `Challenge_08/skill` 等价替换 |
| 运行期输入 `/input/case.json` + `task.md`；按实际文件读，不按标签猜 | ✅ | Workflow 第 1 步；`output_contract` 原样透传；缺失字段写 null/unknown |
| 工作在 `/app/work`，最终产物与 `result.json` 在 `/app/output` | ✅ | Workflow 路径约定；`slidespec.json`、`source_material.txt` 在 `/app/work`，其余在 `/app/output` |
| `result.json` 含全部 `output_contract` 字段与 `case_id` | ✅ | `assemble_result.py --contract /input/case.json`；本地 4 案 `result.output_contract` 均含 audience/duration/pages/goal/narrative |
| 诚实 status、sources、uncertainty、change records | ✅ | `status=complete/partial` 由验证决定；`source_check.json`；`limits`；`manifest.json` 记录 hash/rc/时间 |
| 可编辑 Office 产物应有**真实渲染**的 PDF/PNG 预览 | ❌（本地）/ ✅（运行期路径已定义） | 本机无 office-renderer，未渲染、未声称；SKILL 第 9 步规定运行期用 office-renderer 出 PDF/PNG 并写路径 |
| 部分结果必须说明限制 | ✅ | 负例 `result.limits = "status is partial: all_pass=True, all_anchored=False"`；`failure.json` 列出 2 条问题 |
| 不虚构缺失软件状态或科学数据 | ✅ | `renderer_available=false`；源材料为原文逐字摘录；未编造 DOI/数字/GitHub |
| 预算：64 次模型请求 / 900 s / 16384 tokens per response | ✅（设计值） | 单案 1 次读材料 + 1 次写 spec + 4 次脚本；本机 4 案约 43 s；未做模型调用计数（无官方 harness） |
| Skill 资源 ≤50 个 UTF-8 文本文件、单文件 ≤500 KB、总 ≤2 MB、无符号链接 | ✅ | 实测 11 文件 / 85,099 B / 最大 26,301 B；无 symlink（测试 L） |
| 实际输入文件与原论文是事实依据，不按错误领域标签补造数据 | ✅ | `works/source_material.txt` 为 Nature 原文 30 条逐字摘录（DOI 10.1038/s41586-023-06735-9）；所有 source 指向逐字句 |

## D. 评分维度自查（证据映射，不含官方分数）

| 维度 | 分值 | 本作品对应证据 | 状态 |
|---|---|---|---|
| 实际效果 · 任务完成度 | 15 | 4 案例全部产出 6 个必需文件；3 正向 `complete`；每页 title/bullets/notes | ✅ |
| 实际效果 · 结果正确性 | 15 | 来源逐字锚定 15/15；75 个数字可回查；证据强度与来源匹配；负例夸大被拦 | ✅（计算/语义正确性仍未经领域专家复核） |
| 实际效果 · 结果完整性 | 5 | 主线（问题-方法-结果-局限-结论）、页结构、图表引用、讲解逻辑、模板约束、导出渲染六方面：前五项有产物，导出渲染 ⚠️ | ⚠️ |
| 实际效果 · 结果可核验性 | 5 | `source_check` + `page_map` + `manifest`（sha256）+ `speaker_notes` + 测试日志 | ✅ |
| 使用增益 · 质量增益 | 15 | 同材料两版听众：术语密度 19/13 vs 1/41、标题零重合、notes 不复用 | ✅（绝对表现） |
| 使用增益 · 效率增益 | 5 | 单案 4 脚本约 10.7 s；页预算与模板减少返工；**无基础 Agent 对照** | ⚠️ 无法给相对数字 |
| 使用增益 · 增益可验证性 | 5 | 108 项断言 + 9 项压力测试可复跑；无 A/B 白板 | ⚠️ |
| 创新增益 · 新增能力 | 5 | 听众矩阵 + 页预算 + 逐页证据强度/问答口径 + 页内数字回查（补脚本盲区） | ✅ |
| 创新增益 · 方法改进 | 5 | 叙事四套模板；`page_map`/`manifest`/`render.json` 诚实记录；负例精确拦截 | ✅ |
| 创新增益 · 创新证据 | 5 | 同材料两版对照与 108 项测试；相对现有方案边界见 `quality_assessment.md` | ✅（缺外部基线） |
| 可靠体验 · 调用与易用性 | 3 | 9 步命令、`$SKILL_DIR`、最小示例、错误码表 | ✅ |
| 可靠体验 · 运行稳定性 | 4 | 4 案例 + 5 V2 回归 + 3 连跑 + 40 页压力测试全过 | ✅ |
| 可靠体验 · 异常处理 | 3 | 非法 JSON/空 slides/坏来源/截断 pptx/缺文件/超预算/缺 notes 均有测试 | ✅ |
| 生态贡献 · 文档完整性 | 3 | SKILL + 4 份报告 + 测试日志 + 示例 | ✅ |
| 生态贡献 · 资源可复用性 | 4 | 10 个共享脚本字节一致；夹具/回归/构建脚本可复用 | ✅ |
| 生态贡献 · 分享推广价值 | 3 | 真实论文案例 + 两版听众 + 可复跑测试；未开源 | ⚠️ |
| **GitHub 公开链接（附加）** | **5** | **未提交，无 `GITHUB_URL.txt`** | ❌ 0 分 |

## E. 本轮 V3「必须完成」逐项核对

| 要求 | 状态 | 证据 |
|---|---|---|
| `SKILL.md` 含 5 个指定二级标题 | ✅ | `## Workflow` / `## Validation` / `## Failure modes` / `## Hard constraints` / `## Budget` |
| Workflow 覆盖：读材料+目标/听众/时长/页数 → 叙事 → 每页主张/强度/问答入 notes → slidespec+source_material → verify → build → validate → assemble → result.json | ✅ | SKILL §Workflow 第 1–8 步；第 9 步渲染 |
| 平台工具适配：office-renderer / font-discovery / pdf-render-tool；运行期出真实 PDF/PNG，本地缺失如实标注 | ✅ | SKILL §平台工具适配表；`render.json` 4 案均 false/null；无 PDF/PNG |
| 含标注「示例（synthetic）」的最小调用示例 | ✅ | SKILL §最小调用示例（示例（synthetic））；`tests/synthetic_demo/` 实测 |
| 正式产物不得入 `skill/` | ✅ | 测试 L：skill 仅 11 个 `.md/.py` 文件，无 pptx/json/pdf/png |
| `scripts/` 逐字节复制 10 个 `.py`；实测包体并报告 | ✅ | SHA256 全等；11 文件 / 85,099 B / 最大 26,301 B（测试 L + `final_report.md` §8） |
| `works/` 新主题 + 两种听众版本，与 V2 不同；≥3 正向 + 1 负例 | ✅ | GNoME 主题（V2 为心衰）；`case_ml_group` vs `case_materials_exp` 同材料两版；+`case_review_board`；+`case_negative_unsourced` |
| 每案例含 6 个指定文件 | ✅ | 4/4 案均有 `presentation.pptx`、`evidence.json`、`slides_text.txt`、`preflight.json`、`source_check.json`、`result.json` |
| `tests/` 新夹具 + `run_tests.py` + `test_v3_output.txt`，覆盖 7 类场景 | ✅ | A–N 共 108 项：V2 回归、非法 JSON(2)、空 slides(2)、截断 pptx(validate 1)、多任务、页预算、听众差异 |
| 压力测试命令与 `tests/stress_output.txt` | ✅ | `stress_output.txt`：9/9 PASS；`stress_ch08.json` |
| 四份报告 | ✅ | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md` |
| 状态：已完成 / 已通过验收（本地）/ 未提交 | ✅ | 本文件与 `final_report.md` 首部 |

## F. 明确未做到 / 不能声称的事项

1. **官方隐藏案例未运行**：没有 `/input/case.json`、白板或官方评分；`works/` 是本地演示案例。
2. **无真实渲染**：未生成 PDF/PNG，字体/配色/母版/溢出未验证；`render.json` 如实为 false/null。
3. **未套用官方模板**：`build_pptx.py` 只生成空白版式；若官方提供母版，需二次套用。
4. **无基础 Agent 对照**：不能声称“相对基础 Agent 提升 X%”。
5. **页数/页内数字不是脚本硬闸门**：分别在 SKILL 规则 + 测试中执行；已在 SKILL 的 Validation 与 Failure modes 中写明。
6. **未提交 GitHub**：未写 `GITHUB_URL.txt`，附加 5 分按 0 计。
