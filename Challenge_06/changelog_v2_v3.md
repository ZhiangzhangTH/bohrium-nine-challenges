# V2 → V3 变更记录（Challenge_06 / ppt-c7b80f0d）

对比对象：

- V2：`Bohrium_Round2/Challenge_06/`（`SKILL.md`、`scripts/`、`tests/`、`example_output/`）
- V3：`Bohrium_Final_Submission/Challenge_06/`（`skill/`、`works/`、`tests/`、四份报告）

V3 的所有 deck、PDF、`result.json` 都由 `works/run_works.py` 重新执行生成；
**没有任何 V2 产物被改名或复制**（V2 的 fixture JSON 仅作为 V2 回归输入保留）。

## 1. 交付结构变化

| 项 | V2 | V3 |
| --- | --- | --- |
| Skill 上传包 | Challenge 根目录（SKILL.md + scripts + tests + example_output 混在一起） | 独立 `skill/`：`SKILL.md`、`SUBMISSION.md`、`scripts/`（10 个 .py）、`references/`（3 个 .md）、`GITHUB_URL.txt` |
| 正式产物 | `example_output/` 4 个案例，随 Challenge 目录一起提交 | 移到 `works/`，**不进入上传包**；3 正向 + 1 负向 |
| 测试 | `tests/` 6 案例 + `test_output.txt` | `tests/` 11 个测试组、107 条断言 + `test_v3_output.txt` + `stress_output.txt` / `stress_ch06.json` |
| 报告 | `README.md`、`SUBMISSION.md`、`acceptance_checklist.md`、`test_log.md` | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md` |
| 路径契约 | 本地把 `/app/work` 与 `/app/output` 合并 | 明确 `input/`（模拟 `/input` + `/app/work`）与 `output/`（模拟 `/app/output`）分离 |
| 渲染记录 | 仅 `evidence.renderer_available=false` | 每案例额外 `output/render_note.json`（工具名/原因/预览路径/字体），区分结构检查与真实渲染 |
| 包体实测 | 未记录 | 16 文件 / 95,799 B / 最大 23,146 B / UTF-8 / 0 symlink |

## 2. SKILL.md 变更

V2 为 11,592 B、8 步管线；V3 为 23,146 B、10 步 Workflow。

新增/改写：

1. **frontmatter description** 扩写用途、输入输出与不适用边界（精读结论、统计图重绘、写作润色）。
2. **Workflow 10 步**，与官方契约对齐：
   读 `/input/case.json` + `task.md` → 平台 `pdf-text-tool`/`ocr-tool`（回退
   `extract_pdf.py`）→ 主线 + 页级主张（source 定位页码/图表号）→
   `slidespec.json` + `source_material.txt` → `verify_sources` → `build_pptx` →
   `validate_outputs --kind pptx` → 平台 `office-renderer` 真实预览 →
   `assemble_result` → 交付自检。
3. **平台工具适配**：明确 5 个官方工具（`pdf-text-tool`、`ocr-tool`、
   `office-renderer`、`pdf-render-tool`、`font-discovery`）的用途、顺序与缺失处置；
   本地缺失时 `renderer_available=false`，**不得声称已渲染**。
4. **渲染诚实声明**：`evidence.json.renderer_available` 由共享构建器固定为 false；
   真实状态以 `render_note.json` 为准。
5. **Validation**：机械检查 6 条 + 人工科学复核 4 条 + 已知限制 4 条
   （图表语义、模板、渲染、文本抽取）。
6. **Failure modes**：16 行"症状→动作"，新增非法 JSON 退 2、空 slides 退 2、
   模板占位符不足、`office-renderer` 缺失、字体回退、PDF 加密、输出目录串案。
7. **Hard constraints**：一页一主张、不编造数字、每页可回溯、notes 不复述、
   result.json 禁手填、渲染诚实、不提交预制答案、包体与预算约束。
8. **Budget**：64 请求 / 900 秒 / 16384 token，附超预算落盘优先级。
9. **最小调用示例**：合成 2 页 slidespec + material + 5 条命令 + 节选 result.json，
   逐字标注 **示例（synthetic，非正式案例结果）**。

删除：V2 中"PPTX→PDF 渲染留待平台 soffice"的单一说法，改为
"平台 `office-renderer` 出预览 + 本地 `render_note.json` 如实记录"。

## 3. 脚本变化（10 个 .py，逐字节来自 Shared_Skills）

V3 的 10 个脚本从 `Bohrium_Final_Submission/Shared_Skills/` **逐字节复制**，
SHA-256 与 `tests/shared_hashes.json` 一致；本题未做任何本地修改。

V2 脚本 → V3（共享模块）的变化（由共享模块维护者完成）：

| 脚本 | 字节 V2→V3 | 变化 | 对本题的影响 |
| --- | --- | --- | --- |
| `build_pptx.py` | 4,086→4,304 | 顶层异常捕获：非法 JSON/缺文件 → stderr `ERROR` + 退出 2 | 非法输入不再 traceback（tests `malformed_json`） |
| `extract_pdf.py` | 1,833→2,051 | 同样的顶层异常捕获 | 坏 PDF 退 2，不抛栈 |
| `inspect_template.py` | 2,352→2,570 | 同样的顶层异常捕获 | 模板读取失败可读 |
| `verify_sources.py` | 2,962→4,767 | 增加 panels 数字锚定、`--strict-numbers`、写文件前 `makedirs`、`note` 说明 | 来源锚定更完整；slides 数字仍不检查（见 §7） |
| `validate_outputs.py` | 6,294→9,723 | 增加 figure/abstract 的 PNG IEND、PDF %%EOF、四要素检查；**pptx 路径 5 项检查未变** | pptx 行为与 V2 一致，回归可对照 |
| `assemble_result.py` | 3,311→4,179 | 增加 `roles`/`layout`/`truncated_panels`、counts 兼容 | result.json 字段更多，仍不手填 |
| `fig_common.py` | 12,557→14,590 | 增加 `png_integrity()`/`pdf_integrity()` | 截断产物可被识别（本题 pptx 不直接用） |
| `render_abstract.py` | 4,621→8,499 | 图形摘要能力增强 | 本题不走该路径 |
| `render_chart.py` / `render_schematic.py` | 5,205/2,474（行为同） | 顶层异常捕获 | 本题不走 |

脚本哈希（前 16 位，完整值见 `tests/shared_hashes.json`）：

| 脚本 | SHA-256 前缀 |
| --- | --- |
| assemble_result.py | `c32fd4344ce609de` |
| build_pptx.py | `ca460ca4a19fb761` |
| extract_pdf.py | `6f980a8f94e7356a` |
| fig_common.py | `34e89d149f05eed3` |
| inspect_template.py | `4e2be52023bc57d2` |
| render_abstract.py | `a03f0c2d110b9a59` |
| render_chart.py | `73f7600775c8b31e` |
| render_schematic.py | `3bf3a7980eba2e25` |
| validate_outputs.py | `4f089fabe7e9ea94` |
| verify_sources.py | `622b2e305c9613e5` |

## 4. 案例（works）变化

### 4.1 主题与命名

| V2 | V3 | 主题 | 内容页 |
| --- | --- | --- | --- |
| case_paper（T 细胞耗竭代谢开关） | case_photocat | BiVO4/WO3 光阳极水氧化 | 5 |
| case_complex（同一论文 8 页多节） | case_cathode | NCM811 高电压正极衰减 | 6 |
| case_paper_lineage / case_tables | case_mycorrhiza | 氮沉降下 ECM 真菌与土壤碳 | 5 |
| case_bad / case_bad_source | case_negative | 负例：UNSPECIFIED + 不存在的 Fig. 9Z + 编造数字 | 4 |

V2 的 `case_paper_lineage`（页码+图表号）能力没有丢，而是变成**所有正向案例的
硬要求**：每页 source 都写 `[Page N] <原文行>`，`run_works.py` 逐条比对
"该行实际所在页"。

### 4.2 生成方式变化

- V2：`case_*.json` 直接对着预置的 `sample_paper.json` 写 source。
- V3：`run_works.py` 先用 PyMuPDF **现场生成 PDF**（`paper_source.json` →
  `paper.pdf`），再跑 `extract_pdf.py` 得到 `paper.json`，由**抽取结果**生成
  `source_material.txt`；source 必须与抽取文本一致。链路是真实的，但论文是合成的。

### 4.3 产物

| 项 | V2 example_output | V3 works |
| --- | --- | --- |
| 案例 | 4 正向 | 3 正向 + 1 负向 |
| 每案例文件 | 6 件（pptx/evidence/slides_text/preflight/source_check/result） | 6 件 + `render_note.json` + `run.log` + `input/`（case/paper_source/spec/pdf/paper.json/material/source_check） |
| pptx 大小 | 38–50 KB | 40,790–45,762 B |
| result.json | 早期 assemble | 新版 assemble（含 `roles`/`layout`/`truncated_panels`/`source_anchoring`/`limits`） |
| 清单 | 无 | `works_manifest.json`：退出码、status、locator、每产物 SHA-256 |

## 5. 测试变化

| 项 | V2 | V3 |
| --- | --- | --- |
| 案例/组数 | 6 案例 + 1 抽取阶段 | 11 个测试组 |
| 断言数 | 未统计（脚本内逐条判断） | 107 条，全部通过 |
| 抽取链路 | 生成 4 页 sample PDF 后抽取 | 2 个新论文（zeolite/exoplanet）现场生成 PDF、抽取、建材料，断言页数/字段/关键词/行前缀 |
| 非法 JSON | 只测 build 退 2（V2 脚本无顶层捕获，实际会 traceback） | 四个脚本都测：退 2 + 无 traceback + 有 ERROR |
| 损坏产物 | 无 | 截断 pptx（中段/非 zip）+ evidence 页数篡改，validate 退 1 |
| 多任务 | 无 | 3 案例顺序 + 同进程 3 次 build，case_id/标题不串 |
| 页码定位 | 只检查 source 含 `[Page N]` 与 Fig/Table | 额外断言"声明页 == 该行实际页"，并把错页码交给 verify 拒绝 |
| V2 回归 | — | 直接使用 V2 的 4 个 fixture + `sample_paper.json` 复跑 |
| 打包完整性 | 无 | 10 个脚本 vs `shared_hashes.json` 快照 |
| 压力 | 无 | `stress_harness.py` 9/9（40 页、CJK、非法输入、截断、drift） |
| 输出 | `test_output.txt`（文本） | `test_v3_output.txt`（UTF-8 JSON，含每条断言明细） |

## 6. 修复/新增清单

**新增**

1. 平台工具适配章节（PDF 抽取、OCR、Office 渲染、字体探测）。
2. `render_note.json` 渲染记录，区分"结构可打开"与"真实渲染"。
3. `[Page N]` 页码与图/表号的联合定位，并在 works/tests 中机械核对。
4. 3 个跨领域合成论文 + 1 个负例，全部走真实抽取链路。
5. 截断 pptx、evidence 篡改、同进程多次 build、错页码等测试。
6. 包体实测（文件数/大小/编码/symlink）。
7. 四份报告（final / checklist / quality / changelog）。

**保留的 V2 行为**

- `evidence.json.slide_index` 从 2 开始（1 是封面）。
- 空 `slides` → build 退出 2，不产 deck。
- `result.json` 只能由 `assemble_result.py` 生成。
- `source` 为空/UNSPECIFIED → verify 退出 1、validate 退出 1、result=partial。

## 7. 未改变/未修复（诚实清单）

1. **模板母版未适配**：`build_pptx.py` 仍是空白版式 + 文本框；`inspect_template.py`
   只能读结构。官方案例如强制 master/layout，本题无法满足。
2. **无真实渲染**：本地无 `office-renderer`/soffice；`renderer_available=false`，
   `preflight` 不等于渲染。
3. **slides bullets 的数字不锚定**：`verify_sources` 只检查 `panels[].points`；
   负例中编造的 `4.8 mA/cm2` 未被拦截。
4. **图号语义不校验**：只查字符串是否出现在材料中（错页码会被发现，错图号不会）。
5. **`result.json.files` 不含 `slides_text.txt` 与 `render_note.json`**：共享脚本
   固定枚举 9 个名字；文件真实存在，报告单独列出。
6. **Harbor 未实跑**、**官方 output_contract 未知**、**GitHub URL 未提供**。

## 8. 复现

```bash
# works（4 案例）
python Challenge_06/works/run_works.py

# V3 测试（11 组 / 107 断言）
python Challenge_06/tests/run_tests.py

# 跨题压力（9 项）
python Bohrium_Final_Submission/Final_Benchmark/stress_harness.py \
  --scripts Challenge_06/skill/scripts --kind pptx \
  --out Challenge_06/tests --label ch06 \
  --shared Bohrium_Final_Submission/Shared_Skills
```
