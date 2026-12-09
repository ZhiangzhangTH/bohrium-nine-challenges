# 平台工具适配（pdf-text-tool / ocr-tool / office-renderer / font-discovery）

官方 `challenge.json.resources` 与本 Skill 相关的运行期工具：

| 工具 | 本 Skill 的用途 | 缺失/失败时的处置 |
| --- | --- | --- |
| `pdf-text-tool` | **首选**：按页抽取论文 PDF 文本（保留页码），结果写 `/app/work/paper.json` 等价结构 | 回退 `scripts/extract_pdf.py`；两者都失败则 `partial`，说明文本不可解析 |
| `ocr-tool` | 扫描版 / 文本层为空时逐页 OCR；记录 `ocr=true`、语言、置信度 | OCR 不可用则不要凭图猜正文，`partial` 并要求可检索 PDF |
| `pdf-render-tool` | 把论文页/预览 PDF 渲染成 PNG，人工核对图表编号与页面内容 | 记 `renderer_available=false`，只做结构预检 |
| `office-renderer` | **真实预览**：`presentation.pptx` → `presentation_preview.pdf` → 逐页 PNG | 记 `renderer_available=false`，不得声称已渲染 |
| `font-discovery` | 查容器可用 CJK 字体，确认换机不崩版 | 记录 `cjk_fonts=[]`，在 `render_note.json` 说明回退字体 |
| `scientific-python` | 提供 pymupdf / python-pptx 依赖 | 缺依赖时脚本非零退出，先安装再重跑 |

## 运行期探测顺序

1. 读 `environment/resources.yaml`，把可用工具名写入 `/app/work/env_probe.json`。
2. 抽取：`pdf-text-tool` → 失败/空文本 → `ocr-tool` → 仍失败 → `extract_pdf.py`。
   把实际工具、页数、空页数写入 `/app/work/extract_note.json`。
3. 构建 + `validate_outputs --kind pptx` 通过后，再调 `office-renderer` 出预览。
4. 预览完成后写 `/app/output/render_note.json`（字段见 `interface.md`）。
5. 工具不存在或调用失败：`renderer_available=false` + `reason`；
   **不得**伪造预览 PDF/PNG，也不得把结构 preflight 当渲染结论。

## 官方「real rendered previews」条款

task.md L84 要求：
> Editable Office/slide/diagram outputs should also have real rendered PDF/PNG previews for inspection.

对应做法：

```text
office-renderer presentation.pptx -> presentation_preview.pdf
pdf-render-tool presentation_preview.pdf -> presentation_preview_p01.png ...
```

预览必须来自**真实渲染器**，不能用 `slides_text.txt` 或 python-pptx 的结构读取
冒充。人工检查项：标题是否溢出、bullet 是否被裁、字号是否 < 18 pt、项目符号
是否丢失、图片是否错位、CJK 是否变方框、页脚/配色是否被覆盖。

## 本地验证状态（诚实声明）

本作品在本地 Windows 10、Python 3.11.9、PyMuPDF 2.0.0、python-pptx 1.0.2 上
真实运行；**本地没有 `office-renderer`、`pdf-render-tool`、`pdf-text-tool`、
`ocr-tool`、`font-discovery`，也没有 LibreOffice/soffice**。因此：

- 本地所有案例的 `render_note.json` 均为 `renderer_available=false`；
- 没有生成 `presentation_preview.pdf/png`；
- 本地只用 `extract_pdf.py` 做文本抽取、用 `validate_outputs --kind pptx` 做结构预检；
- 官方 Linux 容器内的工具可用性与调用参数**未验证**，需在正式运行时按上表探测。

## 模板适配

`build_pptx.py` 用空白版式 + 文本框，不继承模板母版。若 `case.json` 给了模板：

1. `inspect_template.py` 读 masters/layouts/placeholders；
2. 若题目硬性要求模板占位符/页脚/配色，需要在 spec 之外另行排布（本题共享脚本
   不提供该能力），并在 `render_note.json` 记 `template_adapted=false` + 原因；
3. 不得声称「已套用模板」而实际用空白版式。
