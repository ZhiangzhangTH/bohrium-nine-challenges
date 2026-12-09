# 最终报告：学术 PPT 模板与格式适配（ppt-710fbc72）

> 版本：V3（第三轮最终交付）　生成日期：2026-12-09
> 目录：`Bohrium_Final_Submission/Challenge_09/`
> 状态：**已通过验收（本地）**；唯一未验证项为 `pptx → PDF/PNG` 的真实渲染一致性
> （本机无 soffice/LibreOffice，也无平台 `office-renderer`），已在所有产物中如实标注
> `renderer_available=false`。

---

## 1. 结论摘要

V1/V2 被标「部分完成」的原因是同一个：模板只被**解析**，没有被**套用**——
V2 的 `build_pptx.py` 仍然用 `prs.slide_layouts[6]`（空白版式）加手写文本框，
V2 自己的测试日志里逐页写着 `layout='Blank'`
（`Bohrium_Round2/Challenge_09/tests/test_output.txt:301-305`）。

V3 换掉了主路径，新增 `skill/scripts/apply_template.py`：

1. 打开真实 `template.pptx`，读取母版 → 版式 → 占位符；
2. 用 `prs.slides.add_slide(layout)` 让 python-pptx 从**指定版式克隆占位符**；
3. 标题/正文写进克隆出的 `p:ph`；页脚/页码从版式复制 `idx=11/12` 的 latent
   placeholder 到页面（清空 `spPr` 的 `xfrm`，位置继续继承）；
4. 保存后**重新打开** `.pptx` 回读，逐页断言版式名、`is_placeholder`、
   `placeholder_format.idx`、页脚类型、`slidenum` 域、无 `xfrm`、无手写文本框；
5. 断言结果写进 `template_inheritance.json`，失败则 `exit 1`，
   `--finalize` 把 `result.status` 从 `complete` 单向降级为 `partial`。

实测（4 个案例）：内容占位符记录 43 条、逐页断言 309 条 + 全局断言 16 条，
`is_placeholder=True` 与 idx 匹配 **100%**；页面手写文本框 **0**；页脚 **100%**
来自 `type="ftr" idx=11` 占位符；页码 **100%** 为 `slidenum` 域。

---

## 2. 交付物清单

```
Challenge_09/
├── skill/                         # 上传包（只有文本；14 个文件，122,141 B）
│   ├── SKILL.md                   # 15,359 B：Workflow/Validation/Failure modes/Hard constraints/Budget
│   ├── scripts/
│   │   ├── apply_template.py      # 43,485 B：V3 新增（唯一新增脚本）
│   │   ├── assemble_result.py     #  4,179 B ┐
│   │   ├── build_pptx.py          #  4,304 B │
│   │   ├── extract_pdf.py         #  2,051 B │ 10 个共享脚本
│   │   ├── fig_common.py          # 14,590 B │ 与 Shared_Skills/ 逐字节一致
│   │   ├── inspect_template.py    #  2,570 B │（T01 逐文件 SHA-256 比对）
│   │   ├── render_abstract.py     #  8,499 B │
│   │   ├── render_chart.py        #  5,423 B │
│   │   ├── render_schematic.py    #  2,692 B │
│   │   ├── validate_outputs.py    #  9,723 B │
│   │   └── verify_sources.py      #  4,767 B ┘
│   └── examples/
│       ├── synthetic_slidespec.json   # 示例（synthetic）最小 spec
│       └── synthetic_expected.txt     # 示例（synthetic）输出片段
├── works/                         # 本地证据（二进制产物，不进上传包）
│   ├── _fixtures/template.pptx + template_info.json
│   ├── case_alphafold3/  (10 files, 132,688 B)
│   ├── case_compact/     (10 files,  91,917 B)
│   ├── case_longtitle/   (10 files, 108,567 B)
│   ├── case_bad_source/  (10 files,  89,143 B)
│   ├── build_works.py             # 一键重跑全部案例
│   └── build_log.txt              # 本次真实运行的逐命令退出码
├── tests/
│   ├── fixtures/make_template.py  # 模板夹具（full / minimal / no_body）
│   ├── fixtures/cases/*.json      # V3 与 V2 兼容夹具
│   ├── run_tests.py               # 14 用例 / 162 断言
│   ├── test_v3_output.txt         # 真实运行记录
│   ├── stress_output.txt          # 压力测试记录（9/9）
│   └── stress_ch09.json           # 压力测试结构化结果
└── 四份报告（本文件、official_checklist.md、quality_assessment.md、changelog_v2_v3.md）
```

每个案例目录都含：`presentation.pptx`、`evidence.json`、`slides_text.txt`、
`template_info.json`、`preflight.json`、`source_check.json`、`result.json`，
外加 **`template_inheritance.json`**（逐页 版式名 → 占位符 idx → 内容映射）。

---

## 3. 赛题要求 → 实现映射

| 题面要求（task.md） | V3 实现 | 证据 |
|---|---|---|
| 指定模板被真实套用，母版/版式/占位符继承可查 | `add_slide(layout)` + 真实 `p:ph`；回读断言 | `template_inheritance.json` 的 `slides[].placeholder_map[]` |
| 页内内容与源论文/图表对得上 | 每页 `source` 指向图/表/章节；`verify_sources` 逐字锚定 | `source_check.json`（4 案例均 `all_anchored=true`，负例除外） |
| 整册版式一致、可逐页核对 | 同一 `type_scale`；4 个版式统一页脚/页码位置 | `template_inheritance.json` 的 `layouts_used`、`fit` |
| 图表适配/版心约束 | 版式级几何 + `fit` 溢出估计 + 字号阶梯 | `slides[].fit{title,body,body_left,body_right}` |
| 导出渲染一致 | 结构回读已做；渲染交由平台 `office-renderer` | **未验证**：`renderer_available=false`（单列于 §9） |
| 可编辑、可继续编辑 | 全部内容在原生占位符；无图片化文本 | 回读 `shape.has_text_frame`，`slides_text.txt` |
| 结果可核验/可复跑 | 记录 `template_sha256` / `pptx_sha256`；`build_works.py` 一键重跑 | `template_inheritance.json` 顶部两个哈希 |

---

## 4. 模板设计（示例，synthetic）

`tests/fixtures/make_template.py --variant full` 生成 16:9（13.333×7.5 in）模板：

| 版式 | python-pptx index | 占位符 | 版式级几何（标题/正文，in） |
|---|---|---|---|
| 封面版式 | 0 | CENTER_TITLE idx0、SUBTITLE idx1、FOOTER idx11、SLIDE_NUMBER idx12 | 标题 (1.10, 1.95, 11.0, 2.15) |
| 内容版式 | 1 | TITLE idx0、OBJECT 正文 idx1、FOOTER idx11、SLIDE_NUMBER idx12 | 标题 (0.72,0.50,11.9,1.35)；正文 (0.78,2.02,11.75,4.8) |
| 章节版式 | 2 | TITLE idx0、BODY idx1、FOOTER idx11、SLIDE_NUMBER idx12 | 标题 (1.30,2.35,10.6,1.55)；正文 (1.35,4.05,9.6,0.95) |
| 双栏版式 | 3 | TITLE idx0、OBJECT idx1、OBJECT idx2、FOOTER idx11、SLIDE_NUMBER idx12 | 左栏 (0.75,2.02,5.75,4.75)；右栏 (6.85,2.02,5.75,4.75) |

- **1 个母版**「学术汇报母版」：主题字体 `Arial` + `Microsoft YaHei`，主题色
  accent1 `#14636B` / accent2 `#C9A227`；母版层加一条底部细线（母版继承的可见证据）。
- **4 个已命名内容版式**（题面要求 ≥3），都用真实 `p:ph`；另有 7 个保留的默认版式。
- 版式里加装饰矩形（顶部色带、标题下细线、双栏分隔线）——这些形状只定义在版式，
  页面上没有副本；回读断言 `master_decoration_not_copied`。
- 正文项目符号写在版式 `lstStyle` 的 `buChar`，页面段落**不写** `buChar`，
  显示时从版式继承（回读断言 `bullets.inherited_from_layout=true`）。

---

## 5. 实测结果（4 个案例）

| 案例 | 页数 | 版式序列 | 内容占位符记录 | 逐页断言 | 手写文本框 | 页脚占位符 | `result.status` | 继承 `all_pass` |
|---|---|---|---|---|---|---|---|---|
| `case_alphafold3` | 7 | 封面→内容→章节→双栏→内容→双栏→内容 | 16 | 111 | 0 | 7/7 | complete | true |
| `case_compact` | 4 | 封面→内容→内容→内容 | 8 | 60 | 0 | 4/4 | complete | true |
| `case_longtitle` | 5 | 封面→内容→章节→双栏→内容 | 11 | 78 | 0 | 5/5 | complete | true |
| `case_bad_source`（负例） | 4 | 封面→内容→内容→内容 | 8 | 60 | 0 | 4/4 | **partial**（来源缺失） | true |

合计：43 条内容占位符记录、309 条逐页断言、16 条全局断言，全部通过；
手写文本框 **0**；`pptx` 大小 40.9–49.9 KB。

`case_bad_source` 是**故意**的负例：第 3 页 `source=UNSPECIFIED`，
`verify_sources` 与 `validate_outputs` 都 `exit 1`，`result.status=partial`；
它的继承断言仍然独立通过——说明「模板继承」与「来源锚定」是两条互不掩盖的校验。

### 5.1 继承证据（真实回读，非版式名字符串）

`works/case_alphafold3/template_inheritance.json` 第 2 页节选：

```json
"layout": {"requested": "内容版式", "actual": "内容版式", "index": 1,
           "master": "学术汇报母版", "master_index": 0},
"placeholder_map": [
  {"idx": 0, "role": "title", "type": "TITLE (1)", "is_placeholder": true,
   "shape_id": 2, "spPr_has_xfrm": false, "position_inherited_from_layout": true,
   "effective_left_in": 0.72, "layout_left_in": 0.72,
   "effective_top_in": 0.5,  "layout_top_in": 0.5,  "explicit_size_pt": 30.0},
  {"idx": 1, "role": "body", "type": "OBJECT (7)", "is_placeholder": true,
   "shape_id": 3, "spPr_has_xfrm": false, "position_inherited_from_layout": true,
   "effective_left_in": 0.78, "layout_left_in": 0.78,
   "effective_top_in": 2.02, "layout_top_in": 2.02, "explicit_size_pt": 18.0}
],
"footer": {"idx": 11, "is_placeholder": true, "type": "FOOTER (15)",
           "text": "AlphaFold 3 · 研究问题 · Nature 630:493–500 (2024)",
           "from_layout_placeholder": true},
"slide_number": {"idx": 12, "is_placeholder": true, "field": "slidenum", "value": 2},
"non_placeholder_textboxes": 0
```

原始 XML 事实（同一文件）：

- 页面正文占位符：`<p:spPr/>` 为空，**无** `<a:xfrm>` → 位置/尺寸只能来自版式；
- 页面页脚：`<p:ph type="ftr" sz="quarter" idx="11"/>`；
- 页面页码：段落内**恰好 1 个** `<a:fld type="slidenum"><a:t>2</a:t></a:fld>`；
- 页面正文段落 `pPr` 只有 `spcAft` + `defRPr sz="1800"`，**无** `buChar`
  （项目符号来自版式 `lstStyle`）；
- 母版 `spTree` 有「母版底部细线」，页面 `shapes` 里没有同名形状 → 是继承不是复制。

### 5.2 版式约束与字号阶梯

`fit` 块记录 `estimated_lines / capacity_lines / pt / actions / needs_split`：

- `case_longtitle` 第 2 页标题 100 个全角字符：30pt → 28pt → 26pt → 24pt，
  最终 `estimated_lines=3.0 / capacity_lines=3.9`，`needs_split=false`；
  另外 3 页标题均为 1 行，`capacity≈3.1`。
- 正文 18pt、二级 16pt、下限 14pt；双栏左右**各自**估算（左 6.5 行 / 右 6.5 行，
  容量 14.6 行）。
- 超长到无法容纳时（测试 T12，160 字符）如实标 `needs_split=true`，
  字号停在下限 24pt，**不**继续压缩。

---

## 6. 测试结果

`python tests/run_tests.py` → `tests/test_v3_output.txt`：

```
断言：162/162 通过；用例：14/14 通过
总结论: ALL PASS
```

| 用例 | 覆盖点 | 结果 |
|---|---|---|
| T01 | 10 个共享脚本逐字节一致 + `apply_template.py` 不在共享目录 | PASS（10/10 SHA-256 相同） |
| T02 | 模板解析：母版/4 个版式/占位符 idx/版式几何差异/母版装饰 | PASS |
| T03 | 构建 + 继承断言 + **独立回读**（不复用 apply_template 判定代码） | PASS |
| T04 | V2 回归：无 `layout`/`kind` 的旧 spec 仍可构建；共享 `build_pptx.py` 仍用 `Blank` | PASS |
| T05 | 非法 JSON → exit 2，无 traceback | PASS |
| T06 | 空 slides → exit 2 | PASS |
| T07 | 模板缺失 → exit 2，报错含路径与文件名 | PASS |
| T08 | 截断 pptx → validate exit 1；损坏模板 → exit 2 | PASS |
| T09 | 版式名不存在 → exit 2 并列出可用版式 | PASS |
| T10 | 版式缺 BODY → exit 1，拒绝 fallback，不产出 pptx | PASS |
| T11 | 同进程 3 次调用，case_id/版式不串 | PASS |
| T12 | 超长标题 → 阶梯下探到 24pt + `needs_split=true` | PASS |
| T13 | 负例：verify 1 / validate 1 / status partial | PASS |
| T14 | 验证器有效性：篡改 pptx（加手写文本框/改标题）后 `inspect_deck` 必须 `all_pass=false` | PASS |

## 7. 压力测试

```
python Final_Benchmark/stress_harness.py \
  --scripts Challenge_09/skill/scripts --kind pptx \
  --out Challenge_09/tests --label ch09 --shared Shared_Skills
```

结果：**9/9 PASS**（`tests/stress_output.txt`、`tests/stress_ch09.json`）。

| 套件 | 结果 |
|---|---|
| basic：standard / long(40 页) / crossdomain | 3/3 PASS |
| incomplete：`slides=[]` → exit 2 | PASS |
| malformed：非法 JSON → exit 2 且无 traceback | PASS |
| corrupted：截断 pptx → validate exit 1，`all_pass=False` | PASS |
| multi：3 次连续运行，case_id 各自正确 | PASS |
| drift：`skill/scripts` vs `Shared_Skills` 字节一致 | PASS（identical） |

> **覆盖路径说明**：`stress_harness.py` 的 pptx 套件固定调用共享
> `build_pptx.py`，因此它覆盖的是「共享脚本未被改坏 / V2 路径仍可用」，
> **不是** V3 的 `apply_template.py` 主路径。V3 主路径的覆盖在
> `tests/run_tests.py`（T03/T04/T10/T11/T12 与 162 条断言）。两者互补，
> 不能互相替代。

## 8. 包体实测

| 指标 | 实测 | 限制 | 结论 |
|---|---|---|---|
| `skill/` 文件数 | 14 | ≤ 50 | 通过 |
| 单文件最大 | 43,485 B（`apply_template.py`） | ≤ 500 KB | 通过 |
| 合计 | 122,141 B（约 119 KB） | ≤ 2 MB | 通过 |
| 符号链接 | 0 | 无 symlink | 通过 |
| 二进制文件 | 0（模板/pptx 只在 `works/`） | 提交包只收文本 | 通过 |

`works/` 共 44 个文件（4 案例 × 10 + 模板夹具 2 + `build_works.py` + `build_log.txt`），
合计 469,809 B（约 459 KB）；
`Challenge_09/` 全树约 1.27 MB（117 个文件，含 `tests/build` 运行中间件；
该目录可由 `run_tests.py` 随时重建）。

## 9. 未验证项与限制（如实单列）

1. **真实渲染一致性未验证**：本机 `Get-Command soffice/libreoffice` 均无结果，
   平台 `office-renderer` 也未在本会话可用。因此**没有** PDF/PNG 预览，
   `evidence.json` / `template_inheritance.json` / `result.json.limits` 均写
   `renderer_available=false`。结构继承可回读，但「字体替换、图片丢失、备注
   错位、文本框真实换行」必须由平台渲染复核。
2. **模板是示例（synthetic）**：由 `tests/fixtures/make_template.py` 生成，
   不是组织方下发的 `.potx`。真实案例请把 `slidespec.template` 换成实际模板的
   母版/版式名与 idx；`apply_template.py` 不依赖具体名字。
3. **只有 1 个母版**：题面要求「≥2 个母版或 ≥3 个内容版式」，本模板用
   「1 母版 + 4 个已命名内容版式」满足后者；多母版场景脚本逻辑支持（按名称选
   母版），但示例未覆盖。
4. **溢出是估算不是测量**：`fit` 用「版心宽度 / 字号」+ CJK 1em / 拉丁 0.55em
   的确定性模型，可能与真实字体度量有偏差；有渲染器后应以渲染结果为准。
5. **官方隐藏案例未公开**：本报告不包含、也不推测平台 3 个固定案例的
   `case.json` 结构与 `output_contract` 字段；`output_contract` 由本地
   slidespec 提供并原样透传到 `result.json`。
6. **GitHub 链接未提供**：没有可公开的仓库地址，未创建 `GITHUB_URL.txt`，
   不编造链接（该项按 0 分计）。

## 10. 复现步骤

```bash
cd Challenge_09
python works/build_works.py          # 生成模板 + 4 个案例（约 20 s）
python tests/run_tests.py            # 14 用例 / 162 断言（约 40 s）
python ../Final_Benchmark/stress_harness.py \
    --scripts skill/scripts --kind pptx --out tests --label ch09 \
    --shared ../Shared_Skills        # 9/9
```

## 11. 状态判定

- **已通过验收（本地）**：模板母版/版式/占位符继承**真实发生**，并以
  `is_placeholder=True` + `placeholder_format.idx` + `spPr` 无 `xfrm` +
  `ftr idx=11` + `slidenum` 域 + 0 个手写文本框的实际回读证据固定下来；
  4 个案例、43 条占位符记录、325 条断言全部通过；162 条测试断言与 9/9 压力
  测试通过。
- **仍缺一项**：`soffice`/`office-renderer` 的真实渲染一致性验证。该项未完成
  前，不应对外声称「导出与 pptx 渲染一致」。

---

## 补充（最终审核阶段，晚于上文）

上文「未渲染 / renderer_available=false」为 V3 交付时的状态。最终审核发现本机可用 Microsoft PowerPoint COM 16.0，已用 skill/tools/render_preview.ps1 对 works 全部 deck 做**真实渲染**，产出 presentation.pdf + preview/slide-NN.png + ender_check.json。

结果见 Final_Benchmark/preview_render.md：本题全部案例退出码 0、PDF 与 PNG 页数一致、中文无缺字。

仍未验证：Harbor 平台运行期的 office-renderer 渲染一致性（字体替换、母版替换）。
