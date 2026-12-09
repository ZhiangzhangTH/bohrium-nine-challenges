# 变更记录：V2 → V3（ppt-710fbc72）

> 对比对象：
> - V2：`Bohrium_Round2/Challenge_09/`（`build_pptx.py` 空白版式 + 手写文本框）
> - V3：`Bohrium_Final_Submission/Challenge_09/`（`apply_template.py` 真实占位符套用）
>
> 所有「V3 行为」均有本地实跑证据；所有「V2 行为」引自 V2 提交包内的测试日志。

---

## 1. 一句话差异

| | V2 | V3 |
|---|---|---|
| 模板 | `inspect_template.py` 解析出结构，**仅用于校验** | 解析结构后**真正用**：`add_slide(layout)` + 写入 `p:ph` |
| 每页版式 | `layout='Blank'`（V2 日志实测） | `封面版式/内容版式/章节版式/双栏版式` |
| 内容载体 | `add_textbox` | `shape.is_placeholder == True`，idx 0/1/2 |
| 页脚/页码 | 只写在 spec，未进入 pptx | `ftr idx=11` 占位符 + `slidenum` 域 |
| 验证 | 版式名与 template_info 交叉校验（字符串层面） | 保存后回读：版式名 + `is_placeholder` + idx + 无 `xfrm` + 页脚来源 + 0 文本框 |
| 状态 | 「部分完成」 | 「已通过验收（本地）」，渲染一致性单列未验证 |

V2 证据（`Bohrium_Round2/Challenge_09/tests/test_output.txt`）：

```
301:  [INFO] slide 1: layout='Blank'
302:  [INFO] slide 2: layout='Blank'
...
1042: [INFO] slide 1: layout='Blank'
```

V3 证据（`works/case_alphafold3/template_inheritance.json`）：

```
slide 1: layout='封面版式'  placeholder idx=0/1 (is_placeholder=true)
slide 2: layout='内容版式'  placeholder idx=0/1 (is_placeholder=true, no xfrm)
slide 3: layout='章节版式'  ...
slide 4: layout='双栏版式'  placeholder idx=0/1/2
```

---

## 2. 文件级变更

### 2.1 新增

| 文件 | 行数/大小 | 作用 |
|---|---|---|
| `skill/scripts/apply_template.py` | 43,485 B | **V3 主路径**：模板 → 版式 → 占位符写入 → 回读断言 → `template_inheritance.json`；`--finalize` 把继承摘要并入 `result.json` |
| `tests/fixtures/make_template.py` | 12 KB | 生成示例模板（`full` / `minimal` / `no_body` 三个变体） |
| `tests/fixtures/cases/v3_full.slidespec.json` | 3.4 KB | V3 夹具（4 内容页，覆盖 4 版式） |
| `tests/fixtures/cases/v2_compat.slidespec.json` | 2.9 KB | V2 兼容夹具（无 `layout`/`kind`） |
| `tests/run_tests.py` | 30 KB | 14 用例 / 162 断言 |
| `works/build_works.py` | 6 KB | 一键重跑 4 个案例 |
| `works/case_*/template_inheritance.json` | 24–48 KB | 逐页继承证据（新增产物类型） |
| 四份报告 | — | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、本文件 |

### 2.2 保留但未改动

| 文件 | 校验 |
|---|---|
| `skill/scripts/` 下 10 个共享脚本 | 与 `Shared_Skills/` **逐字节一致**（T01 逐文件 SHA-256；stress `drift` 套件 `identical`） |
| `inspect_template.py` | 保留为模板结构清单工具（输出 `template_info.json`） |
| `build_pptx.py` | **未改**，仍走空白版式；仅作为其他题目的共享构建器与 V2 回归对照 |

> 为什么改 `build_pptx.py` 不行：它被 Challenge 06/07/08 共用，改它会影响其他题
> 的产物与回归。V3 因此新增独立脚本，只改本题主路径。

### 2.3 删除/替换

| V2 内容 | V3 处理 |
|---|---|
| `example_output/`（V2 产物目录） | 替换为 `works/`（4 案例，含负例） |
| `tests/make_template.py`（只有 1 个母版、4 个重命名版式） | 替换为 `tests/fixtures/make_template.py`（真实版式几何、装饰、`lstStyle` 项目符号、3 个变体） |
| `tests/run_tests.py`（6 用例） | 替换为 14 用例 / 162 断言 |
| `SKILL.md` 中「build_pptx 不套用占位符」的免责声明 | 改为真实套用说明 + 渲染未验证的单列声明 |

---

## 3. slidespec 结构变更（向后兼容）

### 3.1 新增字段（全部可选）

```jsonc
{
  "subtitle": "封面副标题",
  "template": {
    "section_layout":   {"name": "章节版式"},      // 新增
    "two_column_layout":{"name": "双栏版式"},      // 新增
    "slide_number_on_cover": false,               // 新增
    "placeholder_targets": {
      "body_right": {"idx": 2, "type": "BODY"}    // 新增（双栏右栏）
    }
  },
  "type_scale": {                                 // 新增：字号阶梯
    "title_pt": 30, "body_pt": 18, "body2_pt": 16,
    "subtitle_pt": 18, "footer_pt": 10, "min_body_pt": 14
  },
  "slides": [
    {
      "kind": "two_column",                       // 新增：content|section|two_column
      "layout": "双栏版式",                        // 新增：显式版式名
      "columns": {"left": ["..."], "right": ["..."]},  // 新增
      "footer": "逐页页脚覆盖"                     // V2 已有，V3 真正写入
    }
  ]
}
```

### 3.2 兼容规则

| 输入形态 | V3 行为 |
|---|---|
| 无 `kind`、无 `layout`（V2 格式） | 所有内容页回落到 `template.content_layout`（`tests/fixtures/cases/v2_compat.slidespec.json`，T04 通过） |
| 有 `kind: section` 无 `layout` | 回落到 `template.section_layout` |
| 有 `kind: two_column` 无 `layout` | 回落到 `template.two_column_layout` |
| `bullets` 为字符串数组 | 视为 `level=0` |
| `bullets` 为 `{"text","level"}` | 支持多级，二级用 `body2_pt` |

`slides[]` 仍然只放内容页（封面由 `title`/`subtitle` 生成），因此
`evidence.n_slides == len(slides) + 1`、`validate_outputs` 的页数校验、
`verify_sources` 的 per-slide source 语义都与 V2 保持一致。

---

## 4. 生成行为变更（逐项）

| 行为 | V2 | V3 |
|---|---|---|
| 打开模板 | 忽略模板，`Presentation()` | `Presentation(template_path)`，模板缺失/损坏 → exit 2 |
| 选版式 | `slide_layouts[6]` | 按名称在目标母版下查找；找不到 → exit 2 并列出可用版式 |
| 标题 | `add_textbox` + 32/28pt | 版式克隆的 `TITLE/CENTER_TITLE idx0`，字号由 `title_pt` 阶梯决定 |
| 正文 | `add_textbox` + `"• " + b` | `BODY/OBJECT idx1`（双栏另有 idx2），项目符号由版式 `lstStyle.buChar` 继承 |
| 页脚 | 无 | 从版式复制 `ftr idx=11` 到页面，清空 `xfrm`，写入文本 |
| 页码 | 无 | 复制 `sldNum idx=12`，写入 `<a:fld type="slidenum">` |
| 备注 | `notes_slide.notes_text_frame.text` | 相同 |
| 字体 | Calibri（默认） | 主题 `Arial` + `Microsoft YaHei`；标题主题色 accent1 |
| 溢出 | 无处理 | `fit` 估计 + 阶梯下探 + `needs_split` |
| 失败策略 | 缺版式时静默 Blank | 拒绝 fallback，exit 1/2 |
| 产物 | pptx / evidence / slides_text | 追加 `template_inheritance.json`；`--finalize` 并入 `result.json` |

---

## 5. 模板夹具变更

| 项 | V2 `make_template.py` | V3 `tests/fixtures/make_template.py` |
|---|---|---|
| 母版 | 1 个，仅改 name | 1 个，改 name + 主题字体/主题色 + 母版级装饰线 |
| 版式 | 重命名 0/1/2/6 | 重命名 0–3 并设置**版式级几何**；4 个内容版式（封面/内容/章节/双栏） |
| 占位符 | 依赖默认 | 每个版式显式设 left/top/width/height；页脚/页码统一到底部 |
| 装饰 | 无 | 顶部色带、标题下细线、双栏分隔线、章节/封面色带（都在版式层） |
| 项目符号 | 依赖母版默认 | 版式 `lstStyle` 显式 `buChar`（页面不写） |
| 变体 | 无 | `--variant full|minimal|no_body`（后两者用于负例） |
| 页面尺寸 | 13.333×7.5 | 相同 |

---

## 6. 测试变更

| 项 | V2 | V3 |
|---|---|---|
| 用例数 | 6 | 13 |
| 断言数 | 约 90（结构 + 一致性） | 162 |
| 继承断言 | 版式名/idx 与 `template_info` 字符串比对 | 回读真实 pptx：`is_placeholder`、idx、无 `xfrm`、页脚类型、`slidenum`、0 文本框 |
| 独立回读 | 无 | `run_tests.py` 内置独立回读（不复用 `apply_template` 判定代码） |
| 错误路径 | 空 slides、来源缺失 | 追加：非法 JSON、模板缺失、模板损坏、版式不存在、缺 BODY、截断产物、多任务连续、超长标题 |
| V2 回归 | 无 | T04：旧 spec 仍可构建；共享 `build_pptx.py` 仍 `Blank` |
| 压力测试 | 无 | `stress_harness.py --kind pptx` 9/9 |

---

## 7. 状态变更

| | V2 | V3 |
|---|---|---|
| 自评状态 | 部分完成（partial） | **已通过验收（本地）** |
| 理由 | 母版继承未发生、页脚未写入、无渲染 | 继承真实发生且可回读；页脚/页码为真实占位符；162 断言 + 9/9 压力通过 |
| 仍未完成 | 渲染一致性 | 渲染一致性（`renderer_available=false`）——已单列，不掩盖 |

---

## 8. 迁移提示（给复用者）

1. 把 `slidespec.template.file` 指向真实模板；`master`/`cover_layout`/
   `content_layout` 等名称改成 `template_info.json` 里的真实名字。
2. 若真实模板的正文占位符不是 idx 1/2，改 `placeholder_targets`；
   `apply_template.py` 不写死 idx。
3. 若真实模板没有页脚/页码占位符，`apply_template.py` 会 exit 1 并指出缺哪个
   idx —— 此时应在模板里补占位符，而不是退回文本框。
4. 运行顺序：`inspect_template → verify_sources → apply_template →
   validate_outputs(--preflight 绝对路径) → assemble_result →
   apply_template --finalize`。
5. 共享脚本不要改；需要新行为时新增脚本（本题即 `apply_template.py`）。
