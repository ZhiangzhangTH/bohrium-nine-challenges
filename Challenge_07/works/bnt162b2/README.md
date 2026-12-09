# bnt162b2

正向案例：真实运行 verify → build → validate → assemble，并做真实渲染。材料为公开论文的压缩摘录，数字逐字取自原文。

| 项 | 实测 |
|---|---|
| case_id | `bnt162b2` |
| 标题 | BNT162b2 mRNA 疫苗：6 个月效力与安全性（NEJM 2021） |
| 页数 | 8（1 封面 + 7 内容页） |
| 角色序列 | 问题 → 方法 → 方法 → 结果 → 结果 → 限制 → 结论 |
| status | **complete** |
| preflight | all_pass=True（5/5） |
| 来源锚定 | all_anchored=True, n_problems=0, n_checked=7 |
| 真实渲染 | renderer_available=True, renderer=Microsoft PowerPoint COM (16.0), n_slides=8 |
| 渲染产物 | presentation.pdf=True, preview PNG=8 |

## 步骤退出码 / 耗时

| 步骤 | rc | 秒 |
|---|---|---|
| verify | 0 | 0.22 |
| build | 0 | 1.86 |
| validate | 0 | 1.87 |
| assemble | 0 | 0.22 |
| render | 0 | 7.97 |

## 文件

- `evidence.json` (1743 B)
- `preflight.json` (747 B)
- `presentation.pdf` (293016 B)
- `presentation.pptx` (48930 B)
- `preview/` (8 files)
- `render_check.json` (743 B)
- `result.json` (1702 B)
- `slides_text.txt` (1809 B)
- `slidespec.json` (4828 B)
- `source_check.json` (394 B)
- `source_material.txt` (2962 B)

## 说明

- `presentation.pptx` 是 python-pptx 生成的原生可编辑文本框 + 演讲者备注；不是截图。
- `presentation.pdf` / `preview/*.png` 由本机 PowerPoint COM 真实导出（见 `render_check.json`），不是手绘预览；官方运行时对应 `office-renderer`。
- `evidence.json.renderer_available` 是构建器的能力标志（`build_pptx.py` 恒为 false，它本身不渲染）；渲染结论以 `render_check.json` 为准。
- `result.json.files` 只列 `assemble_result.py` 白名单内的文件，不含 `slides_text.txt` 与 `presentation.pdf`；它们仍在目录中并已在 `tests/run_tests.py` 里断言存在。
