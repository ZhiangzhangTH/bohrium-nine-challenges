# works/ — V3 本地实测产物（非官方隐藏案例）

> 本目录是**本地证据**，不是组织方 3 个固定案例的答案，也不随 Skill 上传。
> 所有夹具均为 2026-12-09 新编写的 synthetic 数据，仅用于验证管线；数值不是实测实验数据。

## 目录约定

每个案例目录包含：

| 文件 | 说明 |
|---|---|
| `spec.json` | 从 `input_table.csv` 抽取的结构化绘图规格（每个 series/行带 source） |
| `source_material.txt` | 真实源材料摘录（被 source 引用的表名/字段/行号/数值） |
| `input_table.csv` | 夹具源表（案例 1–5） |
| `figure.svg` / `figure.png` / `figure.pdf` | 可编辑矢量图、300 dpi 位图、PDF |
| `provenance.json` | `render_chart.py` 生成的图元—来源映射 |
| `source_check.json` | `verify_sources.py` 生成的锚定报告 |
| `preflight.json` | `validate_outputs.py --kind chart` 生成的机械预检 |
| `result.json` | `assemble_result.py` 生成（不是手写） |
| `run_log.txt` | 四段管线的真实退出码与 stdout/stderr |

## 案例

| 目录 | 图型 | 数据（与 V2 不同） | verify | render | validate | assemble | status |
|---|---|---|---|---:|---:|---:|---:|---|
| `bar_wheat_salinity` | grouped bar + SD | 小麦盐胁迫 4 浓度 × CAT/POD/SOD | 0 | 0 | 0 | 0 | complete |
| `heatmap_root_transcriptome` | heatmap | 6 基因 × 5 时间点 log2FC | 0 | 0 | 0 | 0 | complete |
| `line_growth_curve` | line + SD | 3 菌株 × 7 时间点 OD600 | 0 | 0 | 0 | 0 | complete |
| `scatter_dose_response` | scatter | 2 化合物 × 6 个等距浓度 | 0 | 0 | 0 | 0 | complete |
| `negative_missing_source` | bar（负例） | 3 个 NaCl 浓度 × APX；entity `source=UNSPECIFIED` | **1** | 0 | **1** | 0 | **partial** |

负例先通过正常数据完成渲染（`figure.svg/png/pdf`、`provenance.json` 均为有效文件），但
`entities[0].source` 故意写成 `UNSPECIFIED`：`verify_sources.py` 退出 1、
`all_anchored=false`；`validate_outputs.py` 因 `no UNSPECIFIED entity source` 检查失败
退出 1（preflight 9/10）；`assemble_result.py` 如实写 `status=partial`。这条负例证明
「图画得出来」不等于「来源可回溯」。

## 复跑

```bash
python works/build_works.py
```

脚本会重建以上 5 个目录，并写出 `MANIFEST.json`（逐文件字节数 + SHA-256，含与
V2 `example_output/` 同名产物的哈希差异表）。
