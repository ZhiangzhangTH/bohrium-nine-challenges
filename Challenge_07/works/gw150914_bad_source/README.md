# gw150914_bad_source

负例：合法 deck + 一条**材料中不存在**的来源（第 5 页 `§7 Calibration`）。verify_sources 必须 rc=1；build/validate 仍能通过；assemble_result 必须给出 status=partial。本案例用于证明「来源伪造不会被静默放过」，产物是真实脚本输出，没有占位或手写 JSON。

| 项 | 实测 |
|---|---|
| case_id | `gw150914_bad_source` |
| 标题 | GW150914：双黑洞并合的首次直接探测（PRL 2016） |
| 页数 | 8（1 封面 + 7 内容页） |
| 角色序列 | 问题 → 方法 → 方法 → 结果 → 结果 → 限制 → 结论 |
| status | **partial** |
| preflight | all_pass=True（5/5） |
| 来源锚定 | all_anchored=False, n_problems=1, n_checked=7 |
| 真实渲染 | renderer_available=True, renderer=Microsoft PowerPoint COM (16.0), n_slides=8 |
| 渲染产物 | presentation.pdf=True, preview PNG=8 |

## 步骤退出码 / 耗时

| 步骤 | rc | 秒 |
|---|---|---|
| verify | 1 | 0.23 |
| build | 0 | 3.49 |
| validate | 0 | 1.92 |
| assemble | 0 | 0.21 |
| render | 0 | 8.19 |

## 文件

- `evidence.json` (1704 B)
- `preflight.json` (758 B)
- `presentation.pdf` (317991 B)
- `presentation.pptx` (49121 B)
- `preview/` (8 files)
- `render_check.json` (743 B)
- `result.json` (2016 B)
- `slides_text.txt` (1895 B)
- `slidespec.json` (5205 B)
- `source_check.json` (614 B)
- `source_material.txt` (3635 B)

## 说明

- `presentation.pptx` 是 python-pptx 生成的原生可编辑文本框 + 演讲者备注；不是截图。
- `presentation.pdf` / `preview/*.png` 由本机 PowerPoint COM 真实导出（见 `render_check.json`），不是手绘预览；官方运行时对应 `office-renderer`。
- `evidence.json.renderer_available` 是构建器的能力标志（`build_pptx.py` 恒为 false，它本身不渲染）；渲染结论以 `render_check.json` 为准。
- `result.json.files` 只列 `assemble_result.py` 白名单内的文件，不含 `slides_text.txt` 与 `presentation.pdf`；它们仍在目录中并已在 `tests/run_tests.py` 里断言存在。
