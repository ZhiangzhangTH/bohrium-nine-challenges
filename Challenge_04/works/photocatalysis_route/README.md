# photocatalysis_route — 光催化薄膜技术路线：六步流程与两个里程碑

- 状态：**complete**（preflight all_pass=True，source_check all_anchored=True）
- 规模：8 实体 / 7 关系
- 画布：10.0 × 5.0 in @ 300 dpi

## 输入

- `spec.json`：结构化中间表示（实体/关系/来源）
- `source_material.txt`：逐字原文，`verify_sources.py` 的锚定基准

## 图面实体（label 为原文拼写）

| id | kind | label | 原文来源 |
|---|---|---|---|
| `step_1` | step | ①配制前驱体溶胶 | ①配制前驱体溶胶 |
| `step_2` | step | ②旋涂成膜并干燥 | ②旋涂成膜并干燥 |
| `step_3` | step | ③500℃煅烧 | ③500℃煅烧 |
| `step_4` | step | ④光催化降解测试 | ④光催化降解测试 |
| `step_5` | step | ⑤循环稳定性测试 | ⑤循环稳定性测试 |
| `step_6` | step | ⑥表征与归档 | ⑥表征与归档 |
| `ms_1` | milestone | M1薄膜样品完成 | M1薄膜样品完成（步骤③后） |
| `ms_2` | milestone | M2催化性能确认 | M2催化性能确认（步骤④后） |

## 关系（箭头方向即 from→to）

| from | to | type | 原文依据 |
|---|---|---|---|
| `step_1` | `step_2` | leads_to | ①配制前驱体溶胶；②旋涂成膜并干燥 |
| `step_2` | `step_3` | leads_to | ②旋涂成膜并干燥；③500℃煅烧 |
| `step_3` | `step_4` | leads_to | ③500℃煅烧；④光催化降解测试 |
| `step_4` | `step_5` | leads_to | ④光催化降解测试；⑤循环稳定性测试 |
| `step_5` | `step_6` | leads_to | ⑤循环稳定性测试；⑥表征与归档 |
| `step_3` | `ms_1` | leads_to | M1薄膜样品完成（步骤③后） |
| `step_4` | `ms_2` | leads_to | M2催化性能确认（步骤④后） |

## 产物

| 文件 | 字节 |
|---|---|
| `figure.svg` | 11788 |
| `figure.png` | 174181 |
| `figure.pdf` | 47007 |
| `provenance.json` | 2412 |
| `source_check.json` | 407 |
| `preflight.json` | 1421 |
| `result.json` | 2724 |

preflight：10/10 通过，`all_pass=True`

## 限制

- 机械校验只验证「文件存在/文本可编辑/DPI/来源覆盖/PDF-PNG 结构」，不判定科学正确性。
- 布局是「分层流向图」，不是按物理尺寸的装配图：原文只写「置于下方」的空间关系不画箭头，也不保证上下方位与实物一致。
- 含反馈环的输入会走 spring 布局，节点框可能越出画布（共享脚本已知限制，见 tests 报告）。
