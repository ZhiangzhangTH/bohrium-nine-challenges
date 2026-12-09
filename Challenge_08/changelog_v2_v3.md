# CH08 V2 → V3 变更记录

- 基线：`Bohrium_Round2/Challenge_08/`（V2，0.2.0）
- 本版：`Bohrium_Final_Submission/Challenge_08/`（V3，2026-12-09）
- 结论：**脚本零改动（10 个 `.py` 与 `Shared_Skills/` 逐字节一致）**；改动集中在 SKILL 规则、案例、记录物与测试。

---

## 1. 一句话变化

V2 已经能“spec → PPTX → 来源锚定 → 预填 result”，但**页预算、证据强度、页内数字、渲染/模板状态**仍主要靠自述，测试只覆盖 7 个案例。V3 把这些“应该做”变成**可执行断言**，并把“没做到”变成**显式记录**：

1. 页数服从时长 → 规则 + 超预算夹具 + 测试；
2. 每页证据强度 + 问答口径 → notes 三件套 + pptx 读回断言；
3. 页内数字锚定 → 补 `verify_sources` 只查 panels 的盲区（人工 + 测试）；
4. 渲染/模板 → `render.json` / `manifest.json` 如实记录，不再含糊；
5. 负例从“坏来源”升级为“未锚定 + 夸大数字”，同时验证 fail 与 partial。

---

## 2. 目录与交付形态

| V2 | V3 | 变化说明 |
|---|---|---|
| `SKILL.md`（根目录） | `skill/SKILL.md` | 按 V3 约定收进 `skill/`；内容重写 |
| `scripts/`（根目录） | `skill/scripts/` | 10 个 `.py` 原样迁移，字节不变 |
| `example_output/<case>/`（5 案） | `works/<case>/`（4 案） | 重新生成；每案增加 `spec.json`、`page_map.json`、`speaker_notes.md`、`render.json`、`manifest.json` |
| `tests/case_*.json` + `source_material.txt` | `tests/fixtures/` + `tests/regression_v2/` | 新夹具与 V2 回归分离，回归夹具含 V2 材料 |
| `README.md` / `SUBMISSION.md` / `diagnosis.md` / `metadata.json` / `acceptance_checklist.md` / `test_log.md` | `final_report.md` / `official_checklist.md` / `quality_assessment.md` / `changelog_v2_v3.md` | 按 V3 四报告要求合并重写；旧的过程文档不再随包 |

V2 的 82 个文件（含 example_output 与日志）没有直接搬到 V3；V3 的案例全部由 `tests/build_works.py` 重新生成，避免“旧产物冒充新结果”。

---

## 3. 主题与案例

| 项 | V2 | V3 |
|---|---|---|
| 主题 | 住院心衰 30 天再入院风险模型（**合成**临床材料） | GNoME 机器学习材料发现（**真实论文逐字摘录**，Nature 624:80–85, 2023, DOI 10.1038/s41586-023-06735-9） |
| 源材料 | 6 节合成中文材料 | 30 条英文原句（摘要/正文/图注）+ 中文节标题；含 `[S##]` 定位号 |
| 听众版本 | 临床 vs 统计（同一合成材料） | 计算方法组会 vs 材料实验合作者（同一真实材料） |
| 额外正向 | report / complex / timing | review board（12 min / 4 页） |
| 负例 | `case_bad_source`（1 处坏来源） | `case_negative_unsourced`（2 处坏来源 + 2 处夸大 `1,200`） |

主题更换的原因：V2 的合成材料无法证明“页面数字与真实论文一致”；V3 用可公开核对的原文句子，`source` 可以真正逐字回查。

---

## 4. SKILL.md 的结构性变化

| 章节 | V2 | V3 |
|---|---|---|
| frontmatter | name/description（V2） | 保留 name，description 扩写输入/流程/渲染边界 |
| Workflow | 8 步 | **9 步**：新增第 1 步的听众画像与页预算公式、第 4 步的页内数字回查、第 9 步的渲染/版本记录 |
| 适用与不适用 | 无独立章节 | 新增；明确不负责精读/写作/绘图，模板只能二次套用 |
| 输入 / 输出 | 散落 | 新增表：9 类输出文件及生成方式 |
| 听众矩阵 | 无 | 新增 4 类听众（组会/答辩/基金/合作方）的先验、关注、背景比例、术语、证据深度、追问 |
| 叙事模板 | 一句话 | 新增 4 套顺序 + 短汇报压缩规则 |
| notes 规范 | “讲解要点 + 问答口径” | **三件套**：讲解要点 + 证据强度 + ≥2 组 Q→A；建议/事实分离 |
| 页预算 | 写在 Workflow | 公式化 `2 ≤ pages ≤ ceil(duration/3)`，并给 10/15/20/30 min 对照 |
| 平台工具 | 一段本地差异表 | 新增官方 9 项 resources 表：office-renderer / font-discovery / pdf-render-tool / pdf-text-tool / scientific-python / harness 等，逐项写运行期约定与本地状态 |
| Validation | 6 条 | 12 条，分“脚本闸门 / 规则+测试闸门”，明确两个盲区 |
| Failure modes | 4 条 | 15 条：缺图、低清、公式丢失、模板冲突、字体缺失、导出失败、超时、溢出、字段未知等 |
| Hard constraints | 5 条 | 10 条：新增“不伪造渲染/模板状态”“skill 不放正式产物”“不伪造 GITHUB_URL” |
| Budget | 规模 + 依赖 | 新增官方 64 请求/900 s/16384 tokens、单案 10.7 s 实测、包体 85,099 B 实测 |
| 最小示例 | 无独立可执行示例 | 新增 2 页 `示例（synthetic）`，含完整命令与预期；落在 `tests/synthetic_demo/` 并实测 |

---

## 5. 新增的可核查记录物

| 文件 | 作用 | 为什么 V2 不够 |
|---|---|---|
| `page_map.json` | 逐页 claim / evidence_strength / source / qa_count / notes_markers | `evidence.json` 只有 source，没有证据强度；评审无法一眼看到“这页结论有多强” |
| `manifest.json` | 全文件 bytes + sha256、逐页强度、`pipeline_rc`、时间 | `result.files` 只枚举固定文件名，漏 `slides_text.txt`/notes/render；manifest 是完整台账 |
| `render.json` | `renderer_available`、pdf/png、结构检查、字体探测 | V2 只有 `evidence.renderer_available=false` 一个布尔；没有记录“尝试了什么、缺什么” |
| `speaker_notes.md` | 逐页完整 notes | `slides_text.txt` 不含 notes；评审要另开 pptx 才能读讲稿 |
| `failure.json`（负例） | 期望失败、verify rc、problems、status、limits | V2 负例只体现在 source_check；没有“这是预期失败”的显式记录 |

---

## 6. 测试变化（V2 → V3）

| 类别 | V2 | V3 |
|---|---|---|
| 驱动 | `tests/run_tests.py`，7 案 + 听众对比 | `tests/run_tests.py`，**108 项断言**，A–N 14 组 |
| V2 回归 | — | A：5 个 V2 正向夹具在 V3 脚本上重跑；B：2 个 V2 负例 |
| 非法 JSON | 部分覆盖 | D：build 与 verify 均 rc=2、无 traceback、不产文件 |
| 空 slides | 有 | E：rc=2、错误信息含 empty |
| 损坏产物 | 无 | F：截断 pptx → validate rc=1、all_pass=false、assemble partial + limits |
| 多任务连续 | 子进程顺序 | G：3 子进程 + **同进程 3 次 build**，case_id/页数/sha 不串 |
| 页数服从时长 | `case_timing` 单案 | H：4 案合规 + 9 min/5 页夹具判违规 + 记录“脚本不拦” |
| 听众差异 | 临床版无统计术语 | I：术语密度（19/13 vs 1/41）、标题零重合、notes 零复用、每页 ≥2 Q&A |
| 页内数字 | 无 | J：75 个正向 token 全过；source 锚定但数字改成 `1,200` 的夹具被测试侧抓 |
| 负例 | verify rc=1 | K：rc=1、2 problems、partial、limits、failure.json 一致 |
| 包体 | 无 | L：10 脚本字节一致、skill 无正式产物、11 文件/85,099 B |
| 渲染诚实 | 无 | M：4 案均无 PDF/PNG 声明 |
| 备注覆盖 | 只读 spec | N：读真实 pptx 的 notes，19 页全覆盖 |

压力测试：V2 无；V3 用 `Final_Benchmark/stress_harness.py --kind pptx`，**9/9 PASS**（standard / 40 页 / 跨领域 / 空 slides / 非法 JSON / 缺文件 / 截断 / 3 连跑 / 脚本 drift）。

---

## 7. spec / result 契约变化（对调用方的影响）

| 变化 | V2 | V3 | 兼容性 |
|---|---|---|---|
| `n_slides` | 可选/常缺 | 必填 = `len(slides)+1`；`assemble_result` 会写入 `counts.n_slides` | **破坏性**：旧 spec 不填则 `counts` 为空（不影响 build/validate） |
| `output_contract` | 可无 | 建议必填，`assemble_result --contract` 透传 | 向后兼容；不填则 result 无该块 |
| `notes` | 讲解 + 问答 | 三件套 + ≥2 Q&A | **规则破坏性**：旧 spec 仍可 build，但 V3 测试/评审会判不合格 |
| `source` | 可是节标题 | 必须是逐字原句 | 旧 spec 若用节标题仍能锚定（字符串存在），但证据强度弱 |
| 输出目录 | `example_output/<case>` | `works/<case>` | 路径变化；构建脚本改为 `tests/build_works.py` |
| 报告 | 6 个过程文档 | 4 个正式报告 | 旧 README/SUBMISSION 不再随包 |

迁移建议：以 `works/case_ml_group/spec.json` 为模板，补 `n_slides`/`output_contract`，把 notes 改成三件套，`source` 换成逐字句，再跑 5–8 步。

---

## 8. 未改变的部分（刻意保留）

1. **共享脚本一行未改**：`verify_sources.py`、`build_pptx.py`、`validate_outputs.py`、`assemble_result.py` 等的 hash 与 `Shared_Skills/` 完全一致；这样九道赛题可共用、可回归。
2. **`build_pptx.py` 的生成模型不变**：标题页 + 内容页 + 文本框 + notes；不引入模板引擎、不引入生图。
3. **`result.json` 仍由 `assemble_result.py` 装配**：不手写、不改 status。
4. **V2 的五套回归夹具内容不变**：只换路径与运行脚本。

---

## 9. 仍未解决 / 下一版建议

| 问题 | 现状 | 下一版建议 |
|---|---|---|
| 无渲染验证 | 本机无 office-renderer，`render.json=false` | 在平台跑 office-renderer，落 PDF/PNG，并加逐页溢出/字体检查 |
| 模板未套用 | build_pptx 空白版式 | 增加“模板→占位符映射”步骤，或后处理套母版 |
| 页内数字非脚本闸门 | 人工 + 测试 | 建议上游给 `verify_sources.py` 增加 `--kind pptx` 的 slides 数字遍历（需改共享脚本，本版未做） |
| 页预算非脚本闸门 | 规则 + 测试 | 同上，可在 validate 增加 duration/pages 检查 |
| 无基线对照 | 无基础 Agent 运行 | 用官方 harness 跑“无 Skill / 有 Skill”同题对照 |
| 图表未嵌入 | 仅文字引用 Fig. | 若允许，增加图片提取与版式占位（属于相邻课题） |
| `result.files` 不完整 | manifest 补足 | 上游扩展装配器文件枚举 |
