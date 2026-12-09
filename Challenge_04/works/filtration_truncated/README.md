# filtration_truncated — 减压过滤装置：漏斗—抽滤瓶—真空泵/滤液瓶（负例：PDF 截断）

- 状态：**partial**（图本身可渲染，但 PDF 被人为截断，机械校验拦截）
- 规模：4 实体 / 3 关系；画布 9.0 × 4.2 in @ 300 dpi
- PDF：27526 B → **16515 B**（保留 `%PDF` 头，丢失尾部 `%%EOF`）
- 失败检查项：`PDF structurally complete (%%EOF)`

## 说明

本案例先按正常管线生成全部 7 个文件（figure.svg/png/pdf、provenance、source_check、preflight、result），
**随后故意把 figure.pdf 截断到 60%**，再重跑 `validate_outputs` 与 `assemble_result`。
因此目录里 7 个文件齐全，但 `preflight.all_pass=false`、`result.status=partial`。
该案例用于证明：产物损坏不会被静默放过；`status` 由真实 preflight 决定。

复现：`python tests/build_works.py`（每次都会重新生成并再次截断）。
