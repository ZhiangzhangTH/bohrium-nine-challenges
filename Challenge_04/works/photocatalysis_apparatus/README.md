# photocatalysis_apparatus — 光催化反应装置：光照—冷却—在线分析接口

- 状态：**complete**（preflight all_pass=True，source_check all_anchored=True）
- 规模：5 实体 / 3 关系
- 画布：9.0 × 5.0 in @ 300 dpi

## 输入

- `spec.json`：结构化中间表示（实体/关系/来源）
- `source_material.txt`：逐字原文，`verify_sources.py` 的锚定基准

## 图面实体（label 为原文拼写）

| id | kind | label | 原文来源 |
|---|---|---|---|
| `xenon_lamp` | component | 氙灯 | 氙灯(1) |
| `reactor` | component | 石英反应器 | 石英反应器(2) |
| `stirrer` | component | 磁力搅拌器 | 磁力搅拌器(3) |
| `chiller` | component | 冷却水循环机 | 冷却水循环机(4) |
| `gc` | component | 气相色谱仪 | 气相色谱仪(5) |

## 关系（箭头方向即 from→to）

| from | to | type | 原文依据 |
|---|---|---|---|
| `xenon_lamp` | `reactor` | flows_to | 氙灯(1)经石英窗口照射石英反应器(2) |
| `chiller` | `reactor` | flows_to | 冷却水循环机(4)的冷却水经夹套进入石英反应器(2) |
| `reactor` | `gc` | flows_to | 石英反应器(2)的气体产物经取样管路进入气相色谱仪(5) |

## 产物

| 文件 | 字节 |
|---|---|
| `figure.svg` | 7583 |
| `figure.png` | 113799 |
| `figure.pdf` | 29975 |
| `provenance.json` | 1415 |
| `source_check.json` | 410 |
| `preflight.json` | 1423 |
| `result.json` | 2765 |

preflight：10/10 通过，`all_pass=True`

## 限制

- 机械校验只验证「文件存在/文本可编辑/DPI/来源覆盖/PDF-PNG 结构」，不判定科学正确性。
- 布局是「分层流向图」，不是按物理尺寸的装配图：原文只写「置于下方」的空间关系不画箭头，也不保证上下方位与实物一致。
- 含反馈环的输入会走 spring 布局，节点框可能越出画布（共享脚本已知限制，见 tests 报告）。
