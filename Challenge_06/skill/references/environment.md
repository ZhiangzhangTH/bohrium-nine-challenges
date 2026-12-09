# 环境、依赖与路径

## 运行环境（本地实测）

| 项 | 值 |
| --- | --- |
| OS | Windows 10 x64（10.0.26300） |
| Python | 3.11.9 |
| PyMuPDF | 2.0.0（`import fitz`，MuPDF 1.28.5） |
| python-pptx | 1.0.2 |
| matplotlib | 3.8.2（`fig_common.py` 导入时使用 Agg 后端） |
| LibreOffice / soffice | **不存在**（`shutil.which("soffice") == None`） |
| 平台工具 | `office-renderer` / `pdf-render-tool` / `pdf-text-tool` / `ocr-tool` / `font-discovery` 本地均不存在 |

## 安装

```bash
python -m pip install "pymupdf>=1.24" "python-pptx>=1.0" "matplotlib>=3.7"
```

`matplotlib` 只为 `fig_common.py` 的 import 链存在（本 Skill 不画图）；
若只跑 pptx 路径，仍不能删，因为 `build_pptx.py` / `validate_outputs.py`
`import fig_common`。

## 路径

| 用途 | 路径 |
| --- | --- |
| Skill 安装点（官方） | `/skills/weekly-skill/` |
| 脚本 | `/skills/weekly-skill/scripts/*.py`（10 个，需同目录） |
| 输入 | `/input/case.json`、`/input/task.md`、`/input/<paper>.pdf` |
| 中间件 | `/app/work/`（paper.json、source_material.txt、slidespec.json、source_check.json、env_probe.json） |
| 交付 | `/app/output/`（presentation.pptx、evidence.json、slides_text.txt、preflight.json、source_check.json、result.json、render_note.json） |

本地测试用 `works/<case>/input` 与 `output` 模拟上述两个目录（等价，不混用）。

## 依赖风险

1. **PyMuPDF 版本**：`fitz` 在 2.x 会打印 FutureWarning 到 stderr；不影响退出码，
   但检查日志时不要把 warning 当错误。
2. **python-pptx**：`Presentation()` 默认 4:3，`build_pptx.py` 显式设 16:9；
   低版本（<0.6.21）对 notes_slide 支持不同，建议 ≥1.0。
3. **CJK 字体**：pptx 只写字体名（默认主题字体），不嵌入字体；换机打开时若缺
   字体，由 PowerPoint 回退。用 `font-discovery` 确认目标字体，或改用
   Noto Sans CJK SC / Source Han Sans SC。
4. **渲染**：容器无 LibreOffice 时 `office-renderer` 是唯一真实预览途径；
   两者都没有就没有真实渲染，只能结构预检。
5. **编码**：所有 JSON 用 UTF-8 写；`slidespec.json` 可带 BOM（脚本用 `utf-8-sig` 读）。
