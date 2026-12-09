# membrane_apparatus — 膜分离评价装置：进料与渗透/截留双出口

- 状态：**complete**（preflight all_pass=True，source_check all_anchored=True）
- 规模：5 实体 / 4 关系
- 画布：9.0 × 4.6 in @ 300 dpi

## 输入

- `spec.json`：结构化中间表示（实体/关系/来源）
- `source_material.txt`：逐字原文，`verify_sources.py` 的锚定基准

## 图面实体（label 为原文拼写）

| id | kind | label | 原文来源 |
|---|---|---|---|
| `feed_tank` | component | 原料液储罐 | 原料液储罐(1) |
| `pump` | component | 蠕动泵 | 蠕动泵(2) |
| `membrane` | component | 超滤膜组件 | 超滤膜组件(3) |
| `permeate` | component | 渗透液收集瓶 | 渗透液收集瓶(4) |
| `retentate` | component | 浓缩液收集瓶 | 浓缩液收集瓶(5) |

## 关系（箭头方向即 from→to）

| from | to | type | 原文依据 |
|---|---|---|---|
| `feed_tank` | `pump` | flows_to | 原料液储罐(1)经进料管线进入蠕动泵(2) |
| `pump` | `membrane` | flows_to | 蠕动泵(2)出口接超滤膜组件(3)进料口 |
| `membrane` | `permeate` | flows_to | 超滤膜组件(3)渗透侧出口接渗透液收集瓶(4) |
| `membrane` | `retentate` | flows_to | 超滤膜组件(3)截留侧出口接浓缩液收集瓶(5) |

## 产物

| 文件 | 字节 |
|---|---|
| `figure.svg` | 8351 |
| `figure.png` | 114432 |
| `figure.pdf` | 30530 |
| `provenance.json` | 1564 |
| `source_check.json` | 404 |
| `preflight.json` | 1417 |
| `result.json` | 2727 |

preflight：10/10 通过，`all_pass=True`

## 限制

- 机械校验只验证「文件存在/文本可编辑/DPI/来源覆盖/PDF-PNG 结构」，不判定科学正确性。
- 布局是「分层流向图」，不是按物理尺寸的装配图：原文只写「置于下方」的空间关系不画箭头，也不保证上下方位与实物一致。
- 含反馈环的输入会走 spring 布局，节点框可能越出画布（共享脚本已知限制，见 tests 报告）。
