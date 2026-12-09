# membrane_bad_ref — 负例：关系引用被漏抽的压力表（render 应报 unknown entity id）

- 状态：**partial**（负例，按设计在 render 阶段被拦截）
- 规模：3 实体 / 2 关系
- 画布：7.0 × 4.0 in @ 300 dpi

## 输入

- `spec.json`：结构化中间表示（实体/关系/来源）
- `source_material.txt`：逐字原文，`verify_sources.py` 的锚定基准

## 图面实体（label 为原文拼写）

| id | kind | label | 原文来源 |
|---|---|---|---|
| `membrane_pool` | component | 膜分离池 | 膜分离池(1) |
| `pump` | component | 循环泵 | 循环泵(2) |
| `permeate` | component | 渗透液瓶 | 渗透液瓶(4) |

## 关系（箭头方向即 from→to）

| from | to | type | 原文依据 |
|---|---|---|---|
| `membrane_pool` | `pump` | flows_to | 膜分离池(1)出口接循环泵(2) |
| `pump` | `gauge` | flows_to | 循环泵(2)出口接压力表(3) |

## 产物

- `source_check.json`：来源锚定通过（问题不在来源，而在实体缺失）
- `failure.json`：真实 rc / stderr 记录（render 退出码 2）
- `preflight.json`：在 render 中止后的空目录上真实运行 validate_outputs，`all_pass=false`（rc=1）
- `result.json`：`assemble_result.py` 生成，status=partial，并列出 limits

本目录**没有** `figure.svg/png/pdf`、`provenance.json`：渲染在写文件前即被拦截，按诚实原则不伪造这些产物。
