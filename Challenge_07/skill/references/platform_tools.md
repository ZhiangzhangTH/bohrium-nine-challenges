# 官方工具适配：office-renderer / font-discovery / pdf-render-tool

题面 `challenge.json` 的 `resources` 列出本题可用的平台工具（按官方顺序）：
`scientific-python`、`official-deepseek-harness`、`pdf-text-tool`、`pdf-render-tool`、`ocr-tool`、
`latex-compiler`、**`office-renderer`**、`browser-automation`、**`font-discovery`**。
本文件说明本 Skill 在**平台运行时**与**本机（Windows）**分别怎么用它们，以及缺失时如何如实记录。

## 1. office-renderer（PPTX → PDF/PNG，必用）

官方要求：可编辑 Office/slide 产物必须附**真实渲染的 PDF/PNG 预览**，用于检查版式、字体、裁切。

- **平台运行时（首选）**：调用 `office-renderer` 把 `presentation.pptx` 转成
  `presentation.pdf` 与逐页 PNG，把返回的文件路径写进 `render_check.json` 的 `pdf` / `previews`。
  不自行假设其 CLI 形态；以平台注入的调用说明为准。
- **本机实测（2026-12-09）**：`office-renderer` 命令不存在（`Get-Command office-renderer` 无结果），
  `soffice` / `libreoffice` 也不存在；但本机安装了 **Microsoft PowerPoint 16.0**，
  其 COM 接口可完成同样的真实导出。该备用脚本放在仓库 `local_tools/` 下，
  **不随 Skill 包上传**（平台预检拒绝 `.ps1` 资源），仅在 Windows 本机手工执行：

  ```powershell
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File `
    ..\local_tools\render_preview.ps1 -Pptx out\presentation.pptx -OutDir out
  ```

  产出 `out\presentation.pdf`、`out\preview\slide-01.png …`、`out\render_check.json`；
  退出码 `0` 已渲染 / `3` 无渲染器 / `2` 输入缺失 / `1` 导出失败。
  本机实测：2 页探针 → 2 页 PDF（字体 `MicrosoftYaHei-Bold` 已嵌入）+ 2 张 1600×900 PNG。

- **两者都不可用时**：不得声称已渲染。写 `render_check.json`：
  `{"renderer_available": false, "pdf": "", "previews": []}`，在 `result.json.limits`
  与交付说明中写「未渲染验证（no renderer）」。

### renderer_available 的两个来源（不要混淆）

| 字段 | 来源 | 含义 |
|---|---|---|
| `evidence.json.renderer_available` | `build_pptx.py`（共享脚本，恒为 `false`） | **构建器自身不渲染**，只表示「构建阶段没有调用渲染器」 |
| `render_check.json.renderer_available` | 渲染步骤（office-renderer 或 render_preview.ps1） | **本案例是否真的产出了 PDF/PNG**，以此为准 |

`SKILL.md` 与 `result.json` 引用渲染状态时，一律引用 `render_check.json`，并说明
`evidence.json` 的字段是构建器能力标志，不是渲染结论。

## 2. font-discovery（字体发现）

- **平台运行时**：用 `font-discovery` 列出可用字体，确认中文字体（如 Noto Sans CJK SC / Source Han Sans）
  存在，再决定是否需要在模板/文本框中指定字体。
- **本机实测**：`font-discovery` 命令不存在；用 `matplotlib.font_manager` 枚举，
  可用字体含 `Microsoft YaHei`、`SimHei`、`Noto Sans SC`、`SimSun`、`DejaVu Sans`。
- `build_pptx.py` **不显式设置字体**（沿用 python-pptx 默认主题字体），因此：
  - 本机 PowerPoint 渲染会自动落到 `Microsoft YaHei`（PDF 字体名实测 `MicrosoftYaHei-Bold`）；
  - 平台若缺中文字体，可能出现方框/替换，**必须在 `render_check.json` 记录字体名**，
    并在 `result.json.limits` 写明「字体未验证/已替换」。
- 不建议在 spec 中硬编码字体名：不同环境字体名不同，硬编码会把「字体缺失」变成静默替换。

## 3. pdf-render-tool（PDF → 图像）

- **平台运行时**：可用 `pdf-render-tool` 把导出的 PDF 再栅格化，做逐页目视核对（与 office-renderer 的 PNG 互为交叉验证）。
- **本机实测**：命令不存在；本机用 **PyMuPDF**（`fitz`）打开 PDF，核对页数、页面尺寸与嵌入字体名，
  并用 `pypdf` 做结构检查（`%PDF` 头 + `%%EOF`）。

## 4. 其他资源

| 资源 | 本作品用法 |
|---|---|
| `scientific-python` | Python 3.11.9 + python-pptx 1.0.2（构建）、PyMuPDF、pypdf |
| `pdf-text-tool` / `ocr-tool` | 输入为 PDF 时可用 `extract_pdf.py`（PyMuPDF）抽页级文本；本机未用 OCR |
| `latex-compiler` | 不适用（不做公式排版，公式以文本形式给出） |
| `browser-automation` | 不适用 |
| `official-deepseek-harness` | 平台运行时；本机无，未伪造其运行记录 |

## 5. 实测记录（2026-12-09，本机）

```text
Get-Command office-renderer   -> NOT FOUND
Get-Command font-discovery    -> NOT FOUND
Get-Command pdf-render-tool   -> NOT FOUND
Get-Command soffice           -> NOT FOUND
PowerPoint COM                -> OK, Version 16.0
python-pptx                   -> 1.0.2
PyMuPDF                       -> 2.0 (MuPDF 1.28.5)
```

结论：本机**没有**官方 office-renderer，但有等价的真实渲染路径（PowerPoint COM），
因此 works 里的 `presentation.pdf` 与 `preview/*.png` 是**真实导出**，不是手绘或占位；
`render_check.json` 里记录的 `renderer` 为 `Microsoft PowerPoint COM (16.0)`，不冒充官方工具。
