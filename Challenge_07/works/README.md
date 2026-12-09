# works — Challenge 07 本地证据（3 正向 + 1 负例）

> 本目录**不进入**上传的 Skill 包。所有产物由 `tests/build_works.py` 真实调用
> `skill/scripts/` 的 4 个脚本（+ 真实渲染）生成；没有手写 `result.json`，没有占位图。

## 案例

| 案例 | 领域 | 页数 | 角色序列 | status | preflight | 来源锚定 | 渲染 |
|---|---|---|---|---|---|---|---|
| `gw150914` | 引力波天体物理 | 8（1+7） | 问题→方法→方法→结果→结果→限制→结论 | complete | 5/5 | 7 条 0 问题 | PDF 8 页 + 8 PNG |
| `bnt162b2` | 临床疫苗 | 8（1+7） | 同上 | complete | 5/5 | 7 条 0 问题 | PDF 8 页 + 8 PNG |
| `resnet` | 计算机视觉 | 8（1+7） | 同上 | complete | 5/5 | 7 条 0 问题 | PDF 8 页 + 8 PNG |
| `gw150914_bad_source` | 负例 | 8（1+7） | 同上 | **partial** | 5/5（结构无问题） | **1 条失败**（伪造 `§7 Calibration`） | PDF 8 页 + 8 PNG |

三个正向案例的主题与 V2 的 Transformer 夹具**不同**：V2 是 Transformer（NLP），
V3 换成物理（GW150914）、医学（BNT162b2 6 个月随访）、视觉（ResNet），覆盖三种论文类型。

## 每个案例的文件

| 文件 | 说明 |
|---|---|
| `slidespec.json` | 页级规格（输入）：`role/title/bullets/notes/source` + `n_slides` |
| `source_material.txt` | 源材料提取稿（输入）：事实 + SOURCE INDEX + KEY NUMBERS |
| `presentation.pptx` | 原生可编辑文本框 + 演讲者备注（python-pptx） |
| `evidence.json` | 页级证据映射（`slide_index/title/source/n_bullets/has_notes`） |
| `slides_text.txt` | 页面正文速览（**不含**备注） |
| `preflight.json` | 机械校验（5 项） |
| `source_check.json` | 来源锚定（7 条） |
| `result.json` | 机器汇总（`assemble_result.py` 生成） |
| `presentation.pdf` | **真实渲染**的 PDF（8 页，960×540 pt） |
| `preview/slide-01..08.png` | **真实渲染**的逐页 PNG（1600×900） |
| `render_check.json` | 渲染记录（renderer / renderer_available / 字体由 PDF 侧核对） |
| `README.md` | 本案例的实测表（由 `build_works.py` 生成） |

## 渲染事实

- 官方 `office-renderer` 在本机**不存在**（`Get-Command office-renderer` 无结果，`soffice` 也没有）。
- 本机装有 **Microsoft PowerPoint 16.0**，`skill/tools/render_preview.ps1` 通过 COM 真实导出
  `presentation.pdf` + 逐页 PNG；`render_check.json.renderer = "Microsoft PowerPoint COM (16.0)"`。
- 这是一条**等价的真实渲染路径**，不是把文本画成图片；PDF 里字体为 `MicrosoftYaHei` 子集与 Calibri。
- `evidence.json.renderer_available` 恒为 `false`（`build_pptx.py` 不渲染，这是构建器能力标志）；
  **渲染结论以 `render_check.json` 为准**。

## 负例说明

`gw150914_bad_source` 由正向 `gw150914` 复制而来，只把第 5 页的 `source` 改成材料中不存在的
`GW150914, PRL 116, 061102 (2016), §7 Calibration`。结果：

- `verify_sources.py` → **rc=1**，`source_check.json` 记录 `source not found in material`；
- `build_pptx.py` / `validate_outputs.py` → rc=0（结构没问题，问题在证据）；
- `assemble_result.py` → **status=partial**，`limits` 写明 `all_anchored=False`。

它证明「来源伪造不会被静默放过」，同时所有文件都是真实产物——没有为了制造失败而删文件或写假 JSON。

## 已知限制（与 SKILL.md 一致）

1. 不自动嵌入论文图表；页面只写文字要点与图号定位，**没有占位图/假曲线**。
2. 不自动套用组织方模板：`build_pptx.py` 使用默认母版的空白版式（13.333×7.5 in）。
3. `result.json.files` 只列 `assemble_result.py` 白名单内的 4 个文件（不含 `slides_text.txt`/`presentation.pdf`）；
   `result.json.roles` 对 pptx 为空（该字段是 panels 管线遗留）；角色实际写在 spec 与页标题前缀里。
4. 无自动逐页 diff；版本迭代靠保留 spec + 重跑断言。

## 重建

```powershell
python tests/build_works.py
```

该命令会重新跑 verify → build → validate → assemble → render，并重写每个案例的 `README.md`
与 `works/build_report.json`（含每步 rc 与耗时）。
