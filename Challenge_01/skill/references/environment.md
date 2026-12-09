# 运行环境与依赖（Scientific Schematic Renderer）

## 1. 已验证环境

| 组件 | 已验证版本 | 说明 |
| --- | --- | --- |
| OS | Windows 10 x64（10.0.26300） | 本地验收环境 |
| Python | 3.11.9 | `python --version` |
| matplotlib | 3.8.2 | SVG/PNG/PDF 渲染；`Agg` 后端 |
| networkx | 3.4.2 | 有环图 spring 布局 |
| numpy | 1.26.x | matplotlib 依赖 |
| PyMuPDF (`fitz`) | 1.28.5 | 仅 `extract_pdf.py` 使用；PDF 材料解析 |
| CJK 字体 | Microsoft YaHei、SimHei、Noto Sans SC、Noto Serif SC、DengXian、FangSong、KaiTi | 本地实测中文无缺字警告 |

Harbor Linux 容器**未验证**；容器内版本可能不同，运行前用 `python -c "import matplotlib, networkx; print(...)"` 记录实际版本。

## 2. 安装

```bash
# 科学计算与渲染
python -m pip install "matplotlib>=3.6" "networkx>=2.8" "numpy>=1.23"

# 可选：PDF 材料解析（只有在没有平台 pdf-text-tool 时需要）
python -m pip install "PyMuPDF>=1.23"

# Debian/Ubuntu 容器：安装 CJK 字体（任选其一）
apt-get update && apt-get install -y fonts-noto-cjk
# 或把 Source Han Sans SC / SimHei 放到 /usr/share/fonts 后执行 fc-cache -fv
```

安装后可用 `font-discovery`（平台工具）或
`python -c "import matplotlib.font_manager as fm; print(sorted({f.name for f in fm.fontManager.ttflist}))"`
确认字体。

## 3. 路径

| 内容 | 路径 |
| --- | --- |
| Skill 根 | `/skills/weekly-skill/`（评测器安装点） |
| 脚本 | `/skills/weekly-skill/scripts/*.py` |
| 说明 | `/skills/weekly-skill/SKILL.md`、`references/*.md` |
| 输入 | `/input/case.json`、`/input/task.md`、`materials` 指向的文件 |
| 中间件 | `/app/work/spec.json`、`/app/work/source_material.txt` |
| 交付 | `/app/output/` |

## 4. 脚本清单与来源

10 个脚本均从 `Bohrium_Final_Submission/Shared_Skills/` **逐字节复制**，SHA-256 见
`tests/shared_hashes.json`；本 Skill 只把 `render_schematic.py` 作为主渲染器，
其余脚本为同一共享模块的完整副本（chart/abstract/pptx 路径不被本 Workflow 调用）。

| 脚本 | 用途 | 本 Skill 是否调用 |
| --- | --- | --- |
| `verify_sources.py` | 来源锚定 + 数字锚定 | 是（第 4 步） |
| `render_schematic.py` | 实体—关系示意图渲染 | 是（第 5 步） |
| `validate_outputs.py` | SVG/PNG/PDF/provenance 机械预检 | 是（第 6 步） |
| `assemble_result.py` | 组装 result.json | 是（第 7 步） |
| `fig_common.py` | 布局、配色、关系语法、PNG/PDF 完整性 | 被上面四个 import |
| `extract_pdf.py` | PDF 正文抽取（PyMuPDF） | 可选（无 pdf-text-tool 时） |
| `render_chart.py` | 统计图表渲染 | 否（本题不涉及） |
| `render_abstract.py` | 图形摘要渲染 | 否 |
| `build_pptx.py` | PPT 生成 | 否 |
| `inspect_template.py` | 模板检查 | 否 |

## 5. 已知环境风险

- **无 CJK 字体**：PNG/PDF 中文变方框；SVG 仍是 Unicode 文本。处置见
  `tool_adapters.md`。
- **无 networkx**：有环图会 `ImportError`；先安装。
- **matplotlib < 3.6**：`svg.fonttype` 与 `FancyBboxPatch` 行为可能不同；建议 ≥3.6。
- **PyMuPDF 未安装**：`extract_pdf.py` 失败；改用平台 `pdf-text-tool`。
- **磁盘只读/写满**：PNG/PDF 截断；`validate_outputs.py` 的 IEND/%%EOF 检查会报错。
