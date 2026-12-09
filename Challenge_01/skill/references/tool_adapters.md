# 平台工具适配（font-discovery / office-renderer / pdf-render-tool）

官方 `environment/resources.yaml` 在运行期提供以下与本 Skill 相关的工具
（见 `challenge.json.resources`）：

| 工具 | 本 Skill 的用途 | 失败/缺失时的处置 |
| --- | --- | --- |
| `font-discovery` | 查询容器内可用的 CJK 字体，确认中文标签不会变成方框 | 记录 `cjk_fonts=[]`；SVG 仍是可编辑 Unicode 文本，PNG/PDF 可能缺字；在结果中声明 |
| `pdf-render-tool` | 把 `figure.pdf` 渲染成预览图，供人工检查遮挡、误连、文字溢出 | 记 `renderer_available=false`；直接用 `figure.png` 检查，不声称平台已渲染 |
| `office-renderer` | 本 Skill 不产出 Office 文件；若任务要求把图放入 docx/pptx，可用它生成预览 | 同上；不要伪造预览 |
| `scientific-python` | 提供 matplotlib / networkx / numpy 等依赖 | 缺依赖时 `render_schematic.py` 会以非零退出；先安装再重跑 |
| `pdf-text-tool` | 读取 PDF 材料正文（本 Skill 的 `extract_pdf.py` 是本地回退） | 两者都不可用时，明确说明"材料无法解析"，不要凭文件名编造内容 |

## 运行期探测顺序

1. 读 `environment/resources.yaml`，把可用工具名写入 `/app/work/env_probe.json`。
2. 调 `font-discovery`（参数以其 schema 为准）取字体列表，至少确认以下之一存在：
   `Noto Sans CJK SC`、`Noto Sans SC`、`Source Han Sans SC`、`SimHei`、
   `Microsoft YaHei`。把结果写入 `env_probe.json.cjk_fonts`。
3. 渲染完成后，若 `pdf-render-tool` 可用，调用它把 `figure.pdf` 转成预览 PNG，
   记录 `renderer_available=true`、`renderer_tool="pdf-render-tool"`。
4. 若工具不存在或调用失败：在 `result.json` 旁写 `render_note.json`
   （或直接写进运行记录），内容至少包含：

```json
{
  "renderer_available": false,
  "renderer_tool": null,
  "reason": "pdf-render-tool not present in environment/resources.yaml",
  "preview_source": "figure.png (renderer output, inspected manually)"
}
```

**不得**在未调用平台工具时声称"已用平台渲染器生成预览"，也不得把本地
matplotlib 的 PNG 说成平台预览。

## 字体缺失的判定

- SVG 使用 `svg.fonttype=none`，文字以 Unicode `<text>` 保存，字体由查看器解析；
  即使容器无 CJK 字体，SVG 文字仍可编辑、可在有字体的机器上正确显示。
- PNG/PDF 由 matplotlib 栅格化/嵌入字体：无 CJK 字体时 stderr 会出现
  `Glyph ... missing from current font`，图上是方框。此时：
  1. 用 `font-discovery` 确认可用字体；
  2. 安装/指定 Noto Sans CJK SC 或 Source Han Sans SC；
  3. 重跑 `render_schematic.py` 与 `validate_outputs.py`；
  4. 若无法安装，在 `result.json.limits` 或运行记录中写明"位图中文缺字，SVG 不受影响"。

## 本地验证状态（诚实声明）

本作品在提交目录的 `works/` 与 `tests/`（**不随本上传包**）中，于本地 Windows 10、
Python 3.11.9、matplotlib 3.8.2、networkx 3.4.2 上真实运行；**本地没有
`office-renderer`、`pdf-render-tool`、`font-discovery` 这三个平台工具**，因此：

- 运行记录中 `renderer_available=false`；
- 未生成"平台预览"，只生成了渲染器自身的 PNG/PDF；
- 本地用 Microsoft YaHei / Noto Sans SC 实测中文无缺字警告；
- Harbor Linux 容器内的字体与工具可用性**未验证**，需在正式运行时按上述顺序探测。
