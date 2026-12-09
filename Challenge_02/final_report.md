# Challenge 02 V3 最终交付报告

> 赛题：科研数据图表生成与编辑（`challenge-1bd90d8a`）
> 交付目录：`Bohrium_Final_Submission/Challenge_02/`
> 生成/实测日期：2026-12-09（本机 Windows，Python 3.11.9，matplotlib 3.8.2，numpy 1.26.2）

## 0. 状态（三件事分开写）

| 状态 | 结论 | 依据 |
|---|---|---|
| **已完成作品** | **是** | `skill/`（SKILL.md + 10 个脚本）、`works/`（5 案例实测产物）、`tests/`（8 项测试 + 压力测试）与本目录 4 份报告均已落盘 |
| **已通过验收（本地）** | **是（仅本地）** | `works` 4 正向全部 `complete`、1 负例按预期 `partial`；`tests/test_v3_output.txt` 8/8 PASS；`tests/stress_output.txt` 10/10 PASS；`tests/package_audit_output.txt` PASS |
| **未提交** | **是** | 未向平台提交；未生成/未编造 `GITHUB_URL.txt`。官方 3 个固定案例与 `output_contract` 均未公开，本地无法运行 |

「已完成作品」「本地验收」「平台提交」是三种不同状态，不能互相替代。平台最终评分、官方隐藏案例表现与 GitHub 附加分均**未被本报告声称为已获得**。

## 1. 交付物与路径

```
Challenge_02/
├─ skill/
│  ├─ SKILL.md
│  └─ scripts/                      # 10 个 .py，与 Shared_Skills 逐字节一致
├─ works/
│  ├─ build_works.py                # 一键复跑 5 个案例
│  ├─ MANIFEST.json                 # 逐文件大小/SHA-256 + V2 对比
│  ├─ README.md
│  ├─ bar_wheat_salinity/
│  ├─ heatmap_root_transcriptome/
│  ├─ line_growth_curve/
│  ├─ scatter_dose_response/
│  └─ negative_missing_source/
├─ tests/
│  ├─ run_tests.py                  # 8 项回归/异常测试
│  ├─ test_v3_output.txt            # 实测输出
│  ├─ stress_output.txt             # stress_harness 实测输出
│  ├─ stress_ch02.json              # 机器可读压力结果
│  ├─ package_audit.py / package_audit_output.txt
│  ├─ fixtures/                     # 新夹具（V3）
│  └─ v2/                           # V2 回归夹具 + V2 参考图/结果
├─ final_report.md
├─ official_checklist.md
├─ quality_assessment.md
└─ changelog_v2_v3.md
```

`skill/` 内没有任何正式案例产物（无 png/pdf/svg/pptx），只有 SKILL.md 与脚本。

## 2. 方法（真实执行的管线）

每个案例严格按以下顺序执行，脚本输出是唯一事实来源：

```bash
python skill/scripts/verify_sources.py spec.json source_material.txt <case_dir>
python skill/scripts/render_chart.py spec.json <case_dir>
python skill/scripts/validate_outputs.py spec.json <case_dir> --kind chart \
       --preflight <case_dir>/preflight.json
python skill/scripts/assemble_result.py spec.json <case_dir>
```

- `verify_sources.py`：检查每个 entity/relationship 的 `source` 非空、非 `UNSPECIFIED`，且能在真实 `source_material.txt` 中定位；写 `source_check.json`。
- `render_chart.py`：按 spec 原值确定性绘制 bar/line/scatter/heatmap；输出 SVG（`svg.fonttype="none"`，文字可编辑）、PNG（按 `export.dpi`）、PDF、`provenance.json`。
- `validate_outputs.py --kind chart`：检查实际文件是否存在、SVG 可编辑文字数、PNG DPI、PNG `IEND` 完整性、PDF `%%EOF` 完整性、provenance 覆盖与 `UNSPECIFIED`；写 `preflight.json`。
- `assemble_result.py`：读真实 `preflight.json` 与 `source_check.json`，脚本决定 `status`（`all_pass && all_anchored` 才 `complete`）；写 `result.json`，禁止手填。

## 3. works 逐案例实测

| 案例 | 图型 | verify | render | validate | assemble | preflight | PNG (px @ dpi) | SVG `<text>` | result.status |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| `bar_wheat_salinity` | grouped bar + SD | 0 | 0 | 0 | 0 | 10/10 | 1920×1260 @300 | 17 | complete |
| `heatmap_root_transcriptome` | heatmap | 0 | 0 | 0 | 0 | 10/10 | 1800×1380 @300 | 50 | complete |
| `line_growth_curve` | line + SD | 0 | 0 | 0 | 0 | 10/10 | 1920×1260 @300 | 19 | complete |
| `scatter_dose_response` | scatter | 0 | 0 | 0 | 0 | 10/10 | 1740×1260 @300 | 16 | complete |
| `negative_missing_source` | bar（负例，来源缺失） | **1** | 0 | **1** | 0 | 9/10 | 1620×1140 @300 | 14 | **partial** |

产物大小（SVG / PNG / PDF，字节）：

| 案例 | figure.svg | figure.png | figure.pdf |
|---|---:|---:|---:|
| bar_wheat_salinity | 17,576 | 98,057 | 26,102 |
| heatmap_root_transcriptome | 34,341 | 110,645 | 40,833 |
| line_growth_curve | 24,674 | 135,337 | 22,188 |
| scatter_dose_response | 12,180 | 77,341 | 21,467 |
| negative_missing_source | 10,383 | 77,877 | 20,645 |

逐案例要点：

- **bar**：4 个 NaCl 浓度 × CAT/POD/SOD 三酶，mean±SD 全部来自 `input_table.csv`；17 个 `<text>` 元素，CJK 标题/轴标签实测正常显示（见 `figure.png`）。
- **heatmap**：6 基因 × 5 时间点 log2FC，`matrix` 结构经测试 T7 显式校验（6 行 × 5 列，数值型），50 个可编辑文字元素（含 30 个单元格数值）。
- **line**：3 菌株 × 7 时间点 OD600，带 SD 误差线；PNG 1920×1260。
- **scatter**：2 化合物 × 6 个**等距**浓度（2–12 µg/mL，步长 2），因此分类位置与剂量成正比；避免把非等距浓度画成等距。
- **negative**：3 个 NaCl 浓度 × APX 的合法数据正常渲染（`render=0`，figure 三件套 + provenance 均有效），但 entity 的 `source` 故意写成 `UNSPECIFIED`；`verify_sources.py` 退出 1、`all_anchored=false`，`validate_outputs.py` 因 `no UNSPECIFIED entity source` 检查失败退出 1（preflight 9/10），`assemble_result.py` 写 `status=partial` 并给出 `limits`。这条负例证明「图画得出来」不等于「来源可回溯」。

每个案例目录（含负例）均含：`figure.svg`、`figure.png`、`figure.pdf`、`provenance.json`、`preflight.json`、`source_check.json`、`result.json`、`run_log.txt`、`spec.json`、`source_material.txt`、`input_table.csv`。负例的图件本身有效，失败发生在来源锚定与 provenance 检查。

## 4. 测试与压力结果

### 4.1 回归/异常测试（`tests/test_v3_output.txt`）

8/8 PASS：

| 编号 | 覆盖 | 实测 |
|---|---|---|
| T1 | V2 回归 bar | 四段退出码 0/0/0/0，`complete`；V2 的 8 项检查结果全部保留，新增 2 项完整性检查通过；PNG 1800×1200@300 与 V2 一致，SVG 文字数一致 |
| T2 | V2 回归 heatmap | 四段退出码 0/0/0/0，`complete`；PNG 1500×1200@300 与 V2 一致 |
| T3 | 非法 JSON | `render_chart` 退出 2，stderr 无 `Traceback`，无 `figure.svg` |
| T4 | series/categories 长度不符 | `render_chart` 退出 2，错误含 `length 3 != categories 4`，无产物 |
| T5 | 截断 PNG | 完整时 validate=0；截断到 24 B 后 validate=1、`all_pass=false`、PNG DPI 检查失败 |
| T6 | 多任务连续 | 3 条完整管线顺序执行，3 个 `case_id` 各自正确、3 个 `spec_sha256` 互异、无跨案例标题泄漏 |
| T7 | 热图 matrix 结构 | `matrix` 为 5×4 `list[list]`、全部数值、行/列标签数一致，管线 `complete` |
| T8 | 来源缺失 | `verify_sources` 退出 1、`all_anchored=false`；validate=1；`result.status=partial` |

### 4.2 压力测试（`tests/stress_output.txt`）

命令（真实运行）：

```bash
python .../Final_Benchmark/stress_harness.py \
  --scripts .../Challenge_02/skill/scripts \
  --kind chart \
  --out .../Challenge_02/tests \
  --label ch02 \
  --shared .../Shared_Skills
```

结果 **10/10 PASS，exit_code=0**：

- basic：`chart_bar`、`chart_heatmap`、`chart_long`（8×15）、`chart_crossdomain` 均 rc=0；
- `chart_incomplete` rc=2（series 长度 1 vs categories 5）；
- malformed rc=2 且无 traceback；
- missing_file rc=2；
- corrupted rc=1 且 `all_pass=false`；
- multi：`multi0→multi0; multi1→multi1; multi2→multi2`；
- drift：`identical`（与 Shared_Skills 逐字节一致）。

机器可读结果在 `tests/stress_ch02.json`（`n=10, n_pass=10`）。

## 5. Skill 包体实测

来自 `tests/package_audit_output.txt`（`package_audit.py` 真实统计）：

| 约束（task.md「Harbor技术提交约定」） | 实测 | 结果 |
|---|---|---|
| ≤ 50 个 UTF-8 文本文件 | **11**（SKILL.md + 10 .py） | PASS |
| 单文件 ≤ 500 KB | 最大 **14,590 B**（`fig_common.py`） | PASS |
| 合计 ≤ 2 MB | **72,746 B**（约 71.0 KB） | PASS |
| 无 symlink | 0 | PASS |
| 纯 UTF-8 文本 | 11/11 严格 UTF-8 解码，无 NUL | PASS |
| 无二进制产物 | skill/ 内无 png/jpg/pdf/svg/pptx | PASS |
| 必需章节 | Workflow / Validation / Failure modes / Hard constraints / Budget，5/5 | PASS |
| 脚本 10 个且与 Shared_Skills 逐字节一致 | 10/10 SHA-256 相同 | PASS |

（Shared_Skills 在 V3 制作期间被并行工作流更新；以上审计对应最终一次同步后的快照。）

## 6. V2 → V3 的夹具与哈希差异

V3 使用**全新的 synthetic 夹具**，数据规模、类别、数值均与 V2 不同：

| 图型 | V2 夹具 | V3 夹具 | 关键差异 |
|---|---|---|---|
| bar | 3 组 × 2 基因（1.00/1.82/2.94…） | 4 个 NaCl 浓度 × 3 酶（12.4/18.7/27.3/31.8…） | 组数、系列数、量纲全变 |
| heatmap | 4×4 Pearson（0.75–1.00） | 6×5 log2FC（-2.2–3.8） | 行列数、含负值、语义全变 |
| line | 5 时间点 × 2 组（1.00–3.60） | 7 时间点 × 3 菌株（0.08–1.24） | 时间点、系列数、量级全变 |
| scatter | 6 样本 × 2 组（1.2–5.2） | 6 个等距剂量 × 2 化合物（3.2–52.3） | 横轴语义、量级全变 |
| 负例 | `case_bad` / `case_bad_source`（长度不符、来源缺失） | `negative_missing_source`（合法 3 类 APX，entity source 故意 `UNSPECIFIED`） | 覆盖「图能画但来源不可回溯」；长度不符/截断导出仍在 tests T4/T5 覆盖 |

`works/MANIFEST.json` 记录了 4 个正向案例 × 5 个同名产物（figure.svg / figure.png / figure.pdf / provenance.json / result.json）共 **20 组 SHA-256**，**20/20 全部不同**（`sha256_equal=false`）。完整哈希见 `changelog_v2_v3.md` 附录。PDF 包含生成时间元数据，即使数据相同也不应期待字节一致；这里数据本身也不同。

## 7. 官方 resources 与本地缺失（如实标注）

| 官方 resource | 本交付的用法 | 本地状态 |
|---|---|---|
| `scientific-python` | matplotlib 3.8.2 + numpy 1.26.2 渲染与校验 | 已安装，真实使用 |
| `font-discovery` | 用于确认 CJK 字体家族是否可用 | **本地缺失**：无 CLI、无 `environment/resources.yaml`；改用 `matplotlib.font_manager` 检查到 Microsoft YaHei / SimHei / Noto Sans SC / DejaVu Sans，并人工查看 PNG 中文正常 |
| `office-renderer` | 若 `output_contract` 要求 Office 可编辑件，应在 `build_pptx.py` 后渲染 PDF/PNG 预览 | **本地缺失**；V3 未走 Office 分支，未声称生成预览 |
| `pdf-text-tool` / `pdf-render-tool` / `ocr-tool` / `latex-compiler` / `browser-automation` | 非本图型管线必需 | 未使用，未声称 |

SKILL.md 已写明上述用法与缺失时的处置：CJK 字体不可用时记录限制并可选回退英文标签；Office 预览不可用时如实标注 partial，不伪造预览。

## 8. 限制与未确认（不编造）

1. **官方 3 个固定案例不可见**：本机没有 `/input/case.json`，因此没有运行官方案例；works/tests 全部是本地 synthetic 夹具。不能把本地结果当作官方案例结果。
2. **`output_contract` 未公开**：SKILL 只做 passthrough（`--contract`/`spec.output_contract`），未猜测字段名；本地 `result.json` 含 `case_id/status/files/verification/source_anchoring/counts` 与 `limits`。
3. **figure03 的真实生物源材料未提供**：题面「Primary biological sources for figure03; actual source data for charts」所指文件不在本机；本地数据均为标注为 synthetic 的夹具，不是实测数据，也不是原论文数据。
4. **验证边界**：`validate_outputs.py` 只做机械一致性检查，不从 PNG 反解柱高/点位置与 `values` 比对，也不判断统计方法与显著性是否正确；`verify_sources` 只证明来源字符串可定位，不证明科学结论为真。
5. **色彩空间/ICC 未测**：PNG 为 matplotlib 默认输出，未做 ICC/sRGB 显式校验；题面若要求色彩空间合规，需补测。
6. **字体环境**：只在当前 Windows 环境验证；Linux/macOS 无 CJK 字体时中文可能显示方框，SKILL 已给出处置。
7. **Office 分支未验证**：`office-renderer` 缺失，未产出/未预览 pptx。
8. **GitHub 附加分**：无真实公开链接，未创建 `GITHUB_URL.txt`，不编造 URL；该项按未取得处理。
9. **平台评分未知**：本报告不预测、不编造任何分数或名次。

## 9. 复现命令

```bash
# 1) 重建 works（5 案例 + MANIFEST）
python works/build_works.py

# 2) 回归/异常测试（写出 tests/test_v3_output.txt）
python tests/run_tests.py

# 3) 包体审计（写出 tests/package_audit_output.txt）
python tests/package_audit.py --shared ../Shared_Skills

# 4) 压力测试（写出 tests/stress_output.txt / stress_ch02.json）
python ../Final_Benchmark/stress_harness.py \
  --scripts skill/scripts --kind chart --out tests --label ch02 \
  --shared ../Shared_Skills
```

## 10. 关键证据文件

- 本地验收：`tests/test_v3_output.txt`、`tests/stress_output.txt`、`tests/package_audit_output.txt`
- 逐案例：`works/<case>/result.json`、`preflight.json`、`source_check.json`、`run_log.txt`
- 哈希差异：`works/MANIFEST.json`
- Skill：`skill/SKILL.md`、`skill/scripts/`
