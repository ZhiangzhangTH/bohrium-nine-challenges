# 导出、字体与官方工具（本机实测记录）

## 1. 输出格式

| 文件 | 作用 | 关键参数 | 机械检查 |
|---|---|---|---|
| `figure.svg` | 可编辑源文件（图层/文字/图例均可改） | `svg.fonttype=none`，文字保留为 `<text>` | `<text>` 数 ≥ 实体+标题+图例；不含 `<image>` 位图 |
| `figure.png` | 位图预览 | 画布 in × dpi（默认 300） | 像素尺寸 = 画布×dpi；pHYs DPI ≥ 请求值；IEND 完整 |
| `figure.pdf` | 矢量导出（投稿/汇报） | 页面 = 画布（pt） | 单页；`%PDF` 头 + `%%EOF` 尾；字体嵌入（Type3 或 FontFile） |
| `provenance.json` | 元素级来源与版本 | `spec_sha256` + 每个实体/关系的 source | 覆盖全部实体/关系；无 UNSPECIFIED |

PDF 实测（`works/membrane_apparatus/figure.pdf`，30,530 B）：页面 648×331.2 pt = 9×4.6 in；
PyMuPDF 读出的字体为 `MicrosoftYaHei` / `MicrosoftYaHei-Bold` 子集 —— 中文不是方框。
注意：matplotlib 的 Type3 字体子集**文本不可可靠抽取**（`pypdf.extract_text()` 得到的是字形编码），
所以「中文是否正常」应以**栅格预览目视**为准，`validate_outputs.py` 只做结构检查。

## 2. 字体

- 渲染端配置：由 `skill/scripts/write_matplotlibrc.py` 生成
  `font.family : Microsoft YaHei, SimHei, Noto Sans CJK SC, Noto Sans SC, DejaVu Sans`
- 运行时通过 `MPLCONFIGDIR` 指向一个**临时目录**（脚本把上述 rc 写在其中），避免字体缓存写进提交包。
- 该 rc 不随 Skill 上传：平台预检拒绝无扩展名资源（`unsupported Skill resource: matplotlibrc`），故改为运行时生成。
- 本机实测可用 CJK 字体（`matplotlib.font_manager`）：`Microsoft YaHei`、`SimHei`、`Noto Sans SC`、`Noto Serif SC`。
- matplotlib 3.x **不做逐字形回退**：字体列表里第一个可用字体负责全部字形，所以 CJK 字体必须排在 DejaVu 之前。
- 交付前自查：渲染 stderr 不应出现 `findfont: Font family ... not found`；PDF 预览中中文不得为方框。

## 3. 官方工具：`font-discovery` 与 `office-renderer`

官方题包 `challenge.json` 的 `resources` 列出了 `font-discovery`、`office-renderer`（以及 `scientific-python`、
`pdf-text-tool`、`pdf-render-tool`、`ocr-tool`、`latex-compiler`、`browser-automation`、`official-deepseek-harness`）。
**它们属于平台运行时，不是本仓库自带的二进制。**

本机（Windows 10.0.26300，Python 3.11.9）实测：

| 工具 | 本地是否存在 | 实测方式 | 本 Skill 的替代做法 |
|---|---|---|---|
| `font-discovery` | **否** | `Get-Command font-discovery` 无结果 | `matplotlib.font_manager` 枚举字体 + `skill/scripts/write_matplotlibrc.py` 固定回退链 |
| `office-renderer` | **否** | `Get-Command soffice` / `libreoffice` 无结果，`C:\Program Files\LibreOffice` 不存在 | 本题输出 SVG/PNG/PDF，不需要 Office 渲染；如需 PPTX 预览，平台侧调用 `office-renderer` |
| `pdf-render-tool` | 否 | 同上（平台工具） | 本地用 PyMuPDF 渲染 PDF→PNG 做目视核对 |
| `pdf-text-tool` | 否 | 同上 | 本地用 pypdf 读页数/页面尺寸/结构 |

如果平台运行时提供这些工具，推荐顺序：
1. `font-discovery` 找到目标字体文件 → 把字体名写进 `skill/scripts/write_matplotlibrc.py` 的 `RC_TEXT`（或 `MPLCONFIGDIR` 指向的副本）。
2. `office-renderer` 仅在需要 PPTX/Office 预览时使用；本题图为矢量图，不依赖它。
3. `pdf-render-tool` 渲染 `figure.pdf` 做最终目视核对。

## 4. 复现命令（Windows / PowerShell）

```powershell
python skill/scripts/write_matplotlibrc.py --out "<临时目录>"
$env:MPLCONFIGDIR = "<临时目录>"
python skill/scripts/verify_sources.py   spec.json source_material.txt out\
python skill/scripts/render_schematic.py spec.json out\
python skill/scripts/validate_outputs.py spec.json out\ --kind figure --preflight out\preflight.json
python skill/scripts/assemble_result.py  spec.json out\
```
