# V2 → V3 变更记录（Challenge 02）

> 对比对象：`Bohrium_Round2/Challenge_02/`（V2）→ `Bohrium_Final_Submission/Challenge_02/`（V3）。
> 日期：2026-12-09。所有变更均以真实文件/实测输出为依据，不含推测分数。

## 1. 一句话摘要

V3 不是改文案，而是**重建了可交付结构**：把 V2 的 `SKILL.md + scripts + example_output + tests` 重组为
`skill/`（可上传）+ `works/`（本地实测证据）+ `tests/`（回归/异常/压力/包体审计）+ 4 份报告；用**全新
synthetic 夹具**重跑 4 正向 + 1 负例，并把共享脚本同步到 V3 版本（新增 PNG/PDF 完整性检查、
`--strict-numbers`、更完整的 `result.json` 字段）。

## 2. 结构变更

| 项目 | V2 | V3 | 原因 |
|---|---|---|---|
| Skill 目录 | 根目录散放 `SKILL.md`、`scripts/`、`README.md`、`SUBMISSION.md` 等 | `skill/SKILL.md` + `skill/scripts/`（10 个 .py） | 可直接映射到 `/app/submission`；文档与运行资源分离 |
| 实测产物 | `example_output/case_*`（4 案例） | `works/`（4 正向 + 1 负例，每案例六件套 + run_log + 源表） | 负例、运行日志、源表、哈希清单进入证据链 |
| 测试 | `tests/` 6 案例（4 正向 + 2 异常） | `tests/` 8 项 + `stress_harness` + `package_audit` | 覆盖 V2 回归、非法 JSON、长度不符、截断 PNG、多任务、热图结构、来源缺失 |
| 报告 | `README.md`、`SUBMISSION.md`、`diagnosis.md`、`acceptance_checklist.md`、`test_log.md` | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md` | 按本轮要求重写，逐项引用官方条款 |

## 3. SKILL.md 变更

新增/强化：

- frontmatter 保留 `name`/`description`，description 明确适用/不适用。
- 新增 `## Official resources`：写明官方 `font-discovery` / `office-renderer` 的用法与**本地缺失**的如实标注；`scientific-python` 实际使用；其余工具未使用。
- `## Workflow` 明确四段顺序：`verify_sources → render_chart → validate_outputs → assemble_result`，并给出完整命令块。
- `## Validation` 增补 V3 共享校验：PNG `IEND`、PDF `%%EOF` 结构完整性；明确 `verify_sources` 只是锚定，不是科学认证。
- `## Failure modes` 改为表格式，覆盖非法 JSON/缺文件/长度不符/来源缺失/截断产物/DPI/字体/`output_contract` 缺失/Office 预览缺失。
- `## Hard constraints` 增补：禁止手写坐标、禁止取整、来源必须可定位、`result.json` 脚本组装、不得栅格冒充矢量、提交包只含 UTF-8 文本。
- `## Budget` 保留 64 requests / 900 s / 16384 tokens，并给出节省模型轮次的建议。
- 最小调用示例改为显式「示例（synthetic）」，含 spec、四条命令、预期输出，并声明不是正式案例。

未变：核心数据 schema（`chart_type`/`data`/`entities`/`relationships`/`data_mapping`/`export`）与四段命令接口保持兼容。

## 4. 共享脚本同步（与 `Shared_Skills` 逐字节一致）

V3 制作期间共享模块被并行更新；V3 最终同步的 10 个脚本与 `Shared_Skills` SHA-256 全同。

| 脚本 | V2 字节 | V3 字节 | 关键变化 |
|---|---:|---:|---|
| `fig_common.py` | 12,557 | 14,590 | 新增 `png_integrity()` / `pdf_integrity()`，保留原渲染/布局函数 |
| `validate_outputs.py` | 6,294 | 9,723 | 新增 PNG/PDF 结构完整性检查；abstract 增加四要素/截断记录检查 |
| `verify_sources.py` | 2,962 | 4,767 | 新增 `--strict-numbers` 与 panel points 数值锚定报告 |
| `assemble_result.py` | 3,311 | 4,179 | 新增 `roles`/`layout`/`truncated_panels` 字段；counts 逻辑增强 |
| `render_abstract.py` | 4,621 | 8,499 | 抽象图共享模块更新（本图型未使用） |
| `render_chart.py` | 5,205 | 5,423 | 与 V2 行为兼容；V2 回归 PNG 尺寸/DPI/文字数一致 |
| `render_schematic.py` | 2,474 | 2,692 | 示意图共享更新（本图型未使用） |
| `build_pptx.py` | 4,086 | 4,304 | PPT 共享更新（本图型未使用） |
| `inspect_template.py` | 2,352 | 2,570 | 模板检查共享更新（本图型未使用） |
| `extract_pdf.py` | 1,833 | 2,051 | PDF 抽取共享更新（本图型未使用） |

> 说明：上表 V2 字节数来自 `Bohrium_Round2/Challenge_02/scripts/`；V3 字节数来自当前 `skill/scripts/`。
> 除 `render_chart.py` 外，其余脚本变化不影响本图型；`render_chart.py` 的 V2 回归由 T1/T2 验证。

## 5. works 夹具变更（数据与 V2 不同）

| 图型 | V2 夹具与数据 | V3 夹具与数据 | 差异 |
|---|---|---|---|
| bar | `case_bar`：3 组（对照/低/高）× 2 基因；值 1.00/1.82/2.94、1.00/1.35/1.68 | `bar_wheat_salinity`：4 个 NaCl 浓度 × CAT/POD/SOD；值 12.4/18.7/27.3/31.8 等 | 组数 3→4，系列 2→3，量纲与数值全变 |
| heatmap | `case_heatmap`：4×4 Pearson（0.75–1.00） | `heatmap_root_transcriptome`：6 基因 × 5 时间点 log2FC（-2.2–3.8） | 4×4→6×5，含负值，语义从相关矩阵变转录组 |
| line | `case_line`：5 时间点 × 2 组（1.00–3.60） | `line_growth_curve`：7 时间点 × 3 菌株 OD600（0.08–1.24） | 5→7 时间点，2→3 系列，量级 1.0→0.1 |
| scatter | `case_scatter`：6 样本 × 2 组（1.2–5.2） | `scatter_dose_response`：6 个等距剂量 × 2 化合物（3.2–52.3） | 横轴从样本变为剂量，量级 5→50 |
| 负例 | `case_bad`/`case_bad_source`（V2 两个异常） | `negative_missing_source`（合法 3 类 APX 数据，entity source 故意 `UNSPECIFIED`） | 覆盖「图能画但来源不可回溯」；V2 长度不符/来源缺失路径仍在 tests T4/T8 保留 |

V3 负例的真实行为：

```
verify_sources exit=1, all_anchored=false（missing/UNSPECIFIED source）
render_chart exit=0（图件有效）
validate_outputs exit=1, all_pass=false（no UNSPECIFIED entity source 失败，preflight 9/10）
assemble_result exit=0, result.status=partial
```

## 6. 测试变更（V2 6 案例 → V3 8 项）

| V3 测试 | 对应要求 | 与 V2 的关系 |
|---|---|---|
| T1 V2 回归 bar | 验证共享脚本更新未破坏 V2 行为 | 新增；比较 V2 的 8 项检查、PNG 尺寸/DPI、SVG 文字数 |
| T2 V2 回归 heatmap | 同上 | 新增 |
| T3 非法 JSON | 退 2 无 traceback | V2 未单独覆盖 malformed JSON |
| T4 长度不符 | 退 2 | V2 `case_bad` 类似，但 V3 独立夹具并断言错误文本 |
| T5 截断 PNG | validate 退 1 | 新增；V3 共享校验新增 `IEND` 检查后才可稳定捕获 |
| T6 多任务连续 | 3 条管线无状态泄漏 | 新增；压力测试 multi 也覆盖 |
| T7 热图 matrix 结构 | 显式 5×4 结构与标签校验 | 新增 |
| T8 来源缺失 | verify 退 1 → result partial | V2 `case_bad_source` 类似，V3 保留并断言 partial |

压力测试 10/10 覆盖 long（8×15）、crossdomain、incomplete、malformed、missing_file、corrupted、multi、drift；V2 没有该统一压力入口。

## 7. 行为/契约变更

- `validate_outputs.py` 的检查数从 8 项变为 10 项（新增 PNG 结构、PDF 结构）。V2 的 8 项检查名称与 pass 值全部保留（T1/T2 断言）。
- `result.json` 新增 `roles`、`layout`、`truncated_panels` 字段；chart 案例中为空数组/空对象，不影响图表语义。
- `source_check.json` 新增 `n_numbers`、`numbers_all_anchored`、`numbers_unanchored`、`strict_numbers`；普通图表 `n_numbers=0`。
- `assemble_result.py` 的 `counts` 逻辑保留；V3 spec 显式写 `n_entities`/`n_relationships`，便于结果计数。
- CLI 兼容：四段脚本的参数形式未变；V2 的 `case_bar.json`/`case_heatmap.json` 可直接在 V3 脚本上跑通（T1/T2）。

## 8. 包体合规（V3 新增审计）

`tests/package_audit.py` 实测：

- 文件数 **11**（SKILL.md + 10 .py）≤ 50；
- 最大单文件 **14,590 B** ≤ 500 KB；
- 合计 **72,746 B** ≤ 2 MB；
- symlink **0**；
- 11/11 严格 UTF-8、无 NUL；
- skill/ 内无 png/jpg/pdf/svg/pptx；
- SKILL.md 必需章节 5/5；
- scripts 10 个，与 `Shared_Skills` SHA-256 全同。

## 9. SHA-256 差异（20 / 20 不同）

`works/MANIFEST.json` 的 `v2_comparison` 全量记录如下。V3 为 `works/<v3_case>/<artifact>`，V2 为
`Bohrium_Round2/Challenge_02/example_output/<v2_case>/<artifact>`。

| V3 case | V2 case | artifact | V3 SHA-256 | V2 SHA-256 | equal |
|---|---|---|---|---|---|
| bar_wheat_salinity | case_bar | figure.svg | `314a762301779d4a9f42e78dcb1851a3b59cbf94ffad5ec49b2f4609b5747f5c` | `b598950dac78c165c6a1270d764d1914cc80ec4a8dfb213ce9f4d305f08b30fe` | False |
| bar_wheat_salinity | case_bar | figure.png | `47b14d499b5435a476a7e9c71555341c16510f3b7de1bc40a4f1780223b75474` | `a2f655a9d0d4468332b5f9e18031d5809b02f2fd8cafe76b19c909059e7018cf` | False |
| bar_wheat_salinity | case_bar | figure.pdf | `66a688c914940cc0f893254445b710e338bbb544e51e95db16b45008aabb2e2a` | `3a845c048dd9f10b8d57e360658aeb05517e5fbd55d36597f09cf0b88e3779ab` | False |
| bar_wheat_salinity | case_bar | provenance.json | `15ab8af04b7c131f6c6e1c0ad1ecc49f5d147ca9376d1b360a951b7cb902d2fd` | `9f138987c49938ccc4af104e2044bea5874e2b76bad49d0ebd31fdcb390f25af` | False |
| bar_wheat_salinity | case_bar | result.json | `bebfd1428c564fa5bfda2ed29adda0fd1343f94b6a03a6a92f4c6af474fe85cb` | `0cd18e4ecb8999c3c1c0c4ef6a7f1a53014484955035d0d87c7fdb040937124b` | False |
| heatmap_root_transcriptome | case_heatmap | figure.svg | `0e1f4a54b38ac9aba678b80d2abb43085355dff21eae9243a8fec7e2c626567a` | `04d11e6b64e93f0e9a3bfa1fb5c45462a19b2a959f8af4f1cb49b25f073cba8d` | False |
| heatmap_root_transcriptome | case_heatmap | figure.png | `19cdc559d71dadcc5f318880568827bb468da6c7be7b543a30af928c4b553199` | `5d2d1e2917819cb66b378098d6a385fa5c5fc890810a50747c6e8a6c4409b968` | False |
| heatmap_root_transcriptome | case_heatmap | figure.pdf | `e242ef852364f8d7cfcb722ede732c80067c06da995681d11d952da9c7f6d3e4` | `4b40203626a9714542f26199b5fc5829f254fdf2fb56cdced5898c7ae6430dd1` | False |
| heatmap_root_transcriptome | case_heatmap | provenance.json | `091661a83d7326dc5d8f9e35c464563484b346a4786cdca5e05527e73920050f` | `2d41416f78f0695b2345b887a04872c6382581a78bb25391fb3a0215e858069f` | False |
| heatmap_root_transcriptome | case_heatmap | result.json | `875ae7e97e400f36cb0942f0ad5a81d26fc8489c611be33d89bdaed15ff18865` | `f127e23733a95dc951ca22ed50e6819f2dba11830928cfc7709b4728304fe1d3` | False |
| line_growth_curve | case_line | figure.svg | `52539d4db4caa66cdf0aff769f513a77dee82bf0ee0f74b937c3432acd9e439f` | `1d1c8ff6300f7db360060dc76705582c6e9358b025ff9cb37856fddff76f0120` | False |
| line_growth_curve | case_line | figure.png | `7fc8ccd8e042e025a62e1065510914e1713e651e4d9f032a30bed4157bcd8b0a` | `edcaa092f7f711550defb2b18c668775c3481cba3b9745b6358b2a5be6c640d1` | False |
| line_growth_curve | case_line | figure.pdf | `a2d3b928b7348c75ca25816307bc298ea63b98194a8ae48fdf7412b0542737e9` | `8cc4d1bc5b26bf61a474f20c5e24856763dc82133b1e2766fafdfa9eb0f6161b` | False |
| line_growth_curve | case_line | provenance.json | `71c2628b6a2974f4bc97b3360c5affbcefecfa37ef4b48885ab6b9c7411dd404` | `a94063a33b20499d7c3e037ca0efa0cf44d15faca4f2ee834a7f025c100ff580` | False |
| line_growth_curve | case_line | result.json | `866ba16796842a68c59009f060b1540bf84811885a99a4c7929ddaffd07297b2` | `3fd4dbb6e30b6afde1c20be38cfcd4f21a455d287c139136c3b31694e51b21f8` | False |
| scatter_dose_response | case_scatter | figure.svg | `2f02c8463ae29abac5127174f00bf1e3b3cc96535074b4b474a1d161e1aa1ec9` | `43dc325bf1a72746c1e33f8d489390d8a6ab1e742d67d2e2086b44e7fd5974d9` | False |
| scatter_dose_response | case_scatter | figure.png | `0efa517569dfae641bb221abbaa373f093fb5119992d33da28bbad39707b6412` | `d7fe06d719868f4ba588d18433ec25ed574e1042ed919223bf31a8f36761a52a` | False |
| scatter_dose_response | case_scatter | figure.pdf | `07441b3dd6bddbadac39dd89338fb4c59958a571a379470815cf39fe28f88224` | `7c5dc2b28262aedfa721fc24579bc41066e0a48fb084d652dccdfb9856d0e6b1` | False |
| scatter_dose_response | case_scatter | provenance.json | `00ec042891d5b580ac580f97cb0157c453ca364ce1850038059d7a38e185fcad` | `5d7e7bbb9026b6ace002c27e071ff5c13a99a80841fe4c0b16b46adb99821f8d` | False |
| scatter_dose_response | case_scatter | result.json | `3111b780e114779b5d49e76ecfc27931169b5abe950460eefa9653e9f1d37799` | `2624785fb0b9877706785a40d827cc4b7088bd6b0329f0e10b9a056926d7e2e7` | False |

> PDF 含生成时间元数据，即使数据相同也不应期待字节一致；本表数据本身也不同，20 / 20 不同符合预期。

## 10. 保留 / 删除

**保留**

- 四段脚本接口与数据 schema。
- V2 的 bar/heatmap 夹具（复制到 `tests/v2/` 作为回归输入）。
- 来源锚定 + 脚本组装 status 的核心设计。

**删除/替换**

- V2 的 `example_output/` 不再作为交付产物；V3 用 `works/` 替代（含负例、run_log、源表、哈希）。
- V2 的 `README.md`/`SUBMISSION.md`/`diagnosis.md`/`acceptance_checklist.md`/`test_log.md` 不再作为 V3 正式报告；由 4 份新报告替代。
- V2 的 `tests/_work/` 临时目录不进入 V3 交付；V3 的 `tests/_work/` 为本轮运行缓存，可删除并重跑。

## 11. 状态

- **已完成作品**：是。
- **已通过验收（本地）**：是（T1–T8 8/8；stress 10/10；package audit PASS；works 5/5 符合预期）。
- **未提交**：平台未提交；无 `GITHUB_URL.txt`；官方隐藏案例与 `output_contract` 未公开。
