# works/ — Challenge 06 实测案例（synthetic，非官方案例）

本目录是**本地实测记录**，不进入 Skill 上传包。所有论文都是 `run_works.py` 用
PyMuPDF 现场生成的**合成示例**（数值为编造，仅用于验证管线），不是真实论文，
也不是官方 3 个固定案例。

## 案例

| 案例 | 主题 | 内容页 | 预期 | 实际 |
| --- | --- | --- | --- | --- |
| `case_photocat` | BiVO4/WO3 光阳极太阳能水氧化 | 5 | complete | complete，四步 rc=0 |
| `case_cathode` | NCM811 高电压正极容量衰减 | 6 | complete | complete，四步 rc=0 |
| `case_mycorrhiza` | 氮沉降下外生菌根真菌与土壤碳 | 5 | complete | complete，四步 rc=0 |
| `case_negative` | 负例：UNSPECIFIED source + 不存在的 Fig. 9Z | 4 | partial | partial，verify rc=1 / validate rc=1 |

## 每案例链路

```text
input/case.json + input/paper_source.json + input/slidespec.json
  -> run_works.py 用 pymupdf 生成 input/paper.pdf
  -> skill/scripts/extract_pdf.py        -> input/paper.json
  -> run_works.py 由 paper.json 生成     -> input/source_material.txt（每行 [Page N]）
  -> skill/scripts/verify_sources.py     -> input/source_check.json
  -> skill/scripts/build_pptx.py         -> output/presentation.pptx / evidence.json / slides_text.txt
  -> skill/scripts/validate_outputs.py --kind pptx --preflight output/preflight.json
  -> cp source_check.json output/ ; assemble_result.py -> output/result.json
  -> run_works.py 写 output/render_note.json（renderer_available=false）
```

`run_works.py` 还会做一次**页码解析检查**：把每条 `source` 的 `[Page N]` 与
`paper.json` 中该行实际出现的页比对；正向案例必须全部一致。

## 目录

```text
works/
  run_works.py            一键重跑（先删旧 output 再生成）
  works_manifest.json     每案例退出码、status、locator、文件 SHA-256
  works_run_output.txt    本次完整 stdout
  env_probe.json          本地工具探测（平台工具均不存在）
  case_*/input/           case.json + paper_source.json + slidespec.json
                          + paper.pdf + paper.json + source_material.txt + source_check.json
  case_*/output/          presentation.pptx + evidence.json + slides_text.txt
                          + preflight.json + source_check.json + result.json + render_note.json
  case_*/run.log          该案例的命令、退出码与检查摘要
```

## 复现

```bash
python Challenge_06/works/run_works.py
```

## 渲染状态（诚实说明）

本地没有 `office-renderer`、`pdf-render-tool`，也没有 LibreOffice/soffice，
因此**没有生成真实 pptx→PDF/PNG 预览**；`render_note.json` 全部为
`renderer_available=false`。`preflight.json` 只证明 pptx 能被 python-pptx 打开、
页数/来源字段一致，不证明版面不溢出或字体不丢。平台上应改用 `office-renderer`
出预览（见 `skill/references/tool_adapters.md`）。

## 已知限制

- `build_pptx.py` 用空白版式 + 文本框，不套用模板母版；`case.json` 里没有模板。
- `assemble_result.py` 的 `files` 字典不含 `slides_text.txt` 与 `render_note.json`，
  但这两个文件真实存在于 `output/`。
- 合成 PDF 是单栏、短行、纯 ASCII；真实论文的双栏、图注、公式、表格未覆盖。
- 负例中故意编造的 `4.8 mA/cm2` **不会**被 `verify_sources` 拦截：
  该脚本只对 `panels[].points` 做数字锚定，不检查 slides 的 bullets；
  这类错误只能靠 SKILL.md 规则与人工/模型复核发现。
