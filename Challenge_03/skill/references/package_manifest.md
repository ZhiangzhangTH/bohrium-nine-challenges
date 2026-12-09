# skill/ 包清单与实测约束（Package manifest）

快照时间：2026-12-09 15:19（Asia/Shanghai，UTC+8）
快照来源：`Bohrium_Final_Submission/Shared_Skills/`（共享模块，10 个 `.py`）
生成方式：`Copy-Item` 逐字节复制；下表 sha256 与共享目录逐一比对，全部一致。

## 1. 共享脚本（scripts/，10 个 .py，逐字节一致）

| 文件 | 字节 | sha256 | 与 Shared_Skills 一致 |
|---|---:|---|---|
| scripts/assemble_result.py | 4179 | `c32fd4344ce609de84b6c787582bc2ca6b78ed37e6f2d44b41879ab41454233f` | 是 |
| scripts/build_pptx.py | 4304 | `ca460ca4a19fb761caba63eb6c4639f0868942e0264d7cd4585380f261c3bf32` | 是 |
| scripts/extract_pdf.py | 2051 | `6f980a8f94e7356a161e3416d254a659dbf9b26551273fd836b855a01cd8bc80` | 是 |
| scripts/fig_common.py | 14590 | `34e89d149f05eed38ade4d53fc9acccc9d4deed17f3d9cc1f5e89d0c550c0038` | 是 |
| scripts/inspect_template.py | 2570 | `4e2be52023bc57d2d234d51bfcdbbb41bbcfa51584294c5125b1592fb16e99c7` | 是 |
| scripts/render_abstract.py | 8499 | `a03f0c2d110b9a59333edbae65a5aba3126e023352a94c02c22a75595d20e40d` | 是 |
| scripts/render_chart.py | 5423 | `73f7600775c8b31e9175a93cdc8ce2388950bf933e8db650e62815df50db0e61` | 是 |
| scripts/render_schematic.py | 2692 | `3bf3a7980eba2e2524919521aa03099cabc04e826189b04c0e429b99f5656293` | 是 |
| scripts/validate_outputs.py | 9723 | `4f089fabe7e9ea94dd3e4172b8375409ceb742ad580afa83d96b4469789c4134` | 是 |
| scripts/verify_sources.py | 4767 | `622b2e305c9613e53fc28a789208e8e50cfdf8cbb084d0e3e2c40b019601c211` | 是 |

说明：本挑战实际调用 `verify_sources.py`、`render_schematic.py`、`validate_outputs.py`、
`assemble_result.py`、`fig_common.py` 五个；其余五个是同源共享模块的一部分，为保证与
`Shared_Skills` 完全一致而整体复制（`render_chart.py`/`render_abstract.py`/`build_pptx.py`
本挑战不调用）。

## 2. 本地扩展（1 个 .py）

| 文件 | 字节 | sha256 | 说明 |
|---|---:|---|---|
| render_mechanism.py | 5264 | `61bcec297573c6c84b1b966652de3996e7e916b537201aa3796cd5e503f264b0` | `render_schematic.render` 的调用时包装器：有环布局节点感知边距 + 边裁剪到节点框边界；不修改共享脚本 |

## 3. 文档与示例（文本）

| 文件 | 字节 | 说明 |
|---|---:|---|
| SKILL.md | 20202 | 技能主体（Workflow/Validation/Failure modes/Hard constraints/Budget） |
| references/relationship_grammar.md | 4234 | 关系判定顺序与措辞映射 |
| references/example_synthetic_spec.json | 809 | 最小示例 spec（示例（synthetic）） |
| references/example_synthetic_material.txt | 192 | 最小示例材料（示例（synthetic）） |
| references/package_manifest.md | 本文件 | 包清单与实测 |

## 4. 实测约束（2026-12-09，`tests/run_tests.py` T15 + 本文件复核）

| 约束 | 上限 | 实测 | 结论 |
|---|---|---|---|
| 文件数 | ≤ 50 | 16（含本文件） | 通过 |
| 单文件大小 | ≤ 500 KB | 最大 SKILL.md 20,202 B（19.4 KB） | 通过 |
| 合计大小 | ≤ 2 MB | 约 91.0 KB（精确值见交付目录 `final_report.md`） | 通过 |
| 编码 | UTF-8 文本 | 16/16 可 UTF-8 解码；无二进制 | 通过 |
| 符号链接 | 0 | 0 | 通过 |
| 正式产物 | 不得放入 skill/ | 无 `.png/.pdf/.svg/.pptx`；示例产物只写到 outdir | 通过 |

复测命令：

```bash
python -c "import pathlib,sys; root=pathlib.Path('skill'); fs=[p for p in root.rglob('*') if p.is_file()]; print(len(fs), sum(p.stat().st_size for p in fs), max(fs, key=lambda p:p.stat().st_size))"
```
