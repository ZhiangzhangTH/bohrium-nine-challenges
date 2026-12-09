# gw150914

正向案例：真实运行 verify → build → validate → assemble，并做真实渲染。材料为公开论文的压缩摘录，数字逐字取自原文。

| 项 | 实测 |
|---|---|
| case_id | `gw150914` |
| 标题 | GW150914：双黑洞并合的首次直接探测（PRL 2016） |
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
| verify | 0 | 0.24 |
| build | 0 | 2.65 |
| validate | 0 | 2.69 |
| assemble | 0 | 0.21 |
| render | 0 | 8.32 |

## 文件

- `evidence.json` (1685 B)
- `preflight.json` (747 B)
- `presentation.pdf` (317991 B)
- `presentation.pptx` (49121 B)
- `preview/` (8 files)
- `render_check.json` (743 B)
- `result.json` (1702 B)
- `slides_text.txt` (1895 B)
- `slidespec.json` (4981 B)
- `source_check.json` (394 B)
- `source_material.txt` (3635 B)

## 说明

- `presentation.pptx` 是 python-pptx 生成的原生可编辑文本框 + 演讲者备注；不是截图。
- `presentation.pdf` / `preview/*.png` 由本机 PowerPoint COM 真实导出（见 `render_check.json`），不是手绘预览；官方运行时对应 `office-renderer`。
- `evidence.json.renderer_available` 是构建器的能力标志（`build_pptx.py` 恒为 false，它本身不渲染）；渲染结论以 `render_check.json` 为准。
- `result.json.files` 只列 `assemble_result.py` 白名单内的文件，不含 `slides_text.txt` 与 `presentation.pdf`；它们仍在目录中并已在 `tests/run_tests.py` 里断言存在。
