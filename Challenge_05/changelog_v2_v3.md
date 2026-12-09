# V2 → V3 变更记录（CH05 Graphical Abstract）

- V2 基线：`bohrium/Bohrium_Round2/Challenge_05/`（6 用例、9/10 脚本与共享一致、`render_abstract.py` 本地分叉）
- V3 交付：`bohrium/Bohrium_Final_Submission/Challenge_05/`（5 案例、74 checks + 9 stress、10/10 脚本与共享字节一致）
- 变更日期：2026-12-09

---

## 1. 最重要的变更：共享模块合并（消除 V2 本地分叉）

V2 曾在**本地** `Challenge_05/scripts/render_abstract.py` 加了两处增强（`layout.cols`、跨行 elbow），导致该文件与 `Shared_Skills/render_abstract.py` 不一致（V2 记录 9/10 一致）。

V3 的处理：**先把 V2 增强合并回 `Shared_Skills/render_abstract.py`，再把共享脚本整体复制到 `skill/scripts/`**。因此 V3 的 `skill/scripts/` 10 个 `.py` 与 `Shared_Skills/` **逐字节一致**（`tests/run_tests.py` 的 I 组与 stress 的 `drift` 组均实测 `identical`）。

### 1.1 合并进共享 `render_abstract.py` 的内容

| 变更 | 来源 | 行为 |
|---|---|---|
| 可选 `layout.cols` | V2 本地增强 | 默认 `min(n,4)`；`{"cols":1}` 得到竖排单栏；向后兼容 |
| 跨行 elbow 连接 | V2 本地增强 | 行末 panel 底缘 → 行间水平段 → 下行首 panel 顶缘，不穿板 |
| 截断登记 | V3 新增 | `points>4` 时写 `points_total/points_rendered/truncated` 到 provenance，并返回 `truncated_panels` |
| 自适应 bullet 行距 | V3 新增 | `step = min(0.22, (ph/2-0.20)/条数)`，3 行版式不越出卡片 |
| 导出时间戳剥离 | V3 新增 | SVG `metadata={"Date": None}`；PDF `CreationDate/ModDate=None` |
| SVG clip id 归一化 | V3 新增 | 将内存地址派生的 `p[0-9a-f]{10}` 按出现顺序改为 `clip0/1/...`，使 SVG 字节可复现 |

### 1.2 共享 `validate_outputs.py`

| 变更 | 说明 |
|---|---|
| 四要素闸门 | `missing_roles()` + 别名表（problem/question/background/问题/背景；method/方法；result/findings/结果/量化；conclusion/outlook/结论）；缺任一 → rc=1 |
| PNG 结构完整性 | 新增 `fig_common.png_integrity()`：签名、块长度不越界、IEND；截断 PNG 即使 DPI 元数据可读也 rc=1 |
| PDF 结构完整性 | 新增 `fig_common.pdf_integrity()`：`%PDF` + 尾部 `%%EOF` |
| DPI 空值保护 | `info[2] is not None` 显式判断，避免 `None >= int` 崩溃 |
| 截断登记检查 | `points>4` 的 panel 必须在 provenance 中 `truncated=true` |
| figure/chart 同步 | `validate_figure()` 也加入 PNG/PDF 完整性检查（本地仅对 abstract 做了回归，chart/figure 未实测） |

### 1.3 共享 `verify_sources.py`

- 新增数字锚定：扫描每个 panel 的 `points`，所有 `\d+(\.\d+)?` token 必须出现在材料中（去空白归一化）。
- 新增 `--strict-numbers`：默认只报告（`numbers_all_anchored` / `numbers_unanchored`），加 flag 后数字不锚定即 rc=1。`SKILL.md` 推荐定量图一律加。
- 新增 `os.makedirs(outdir, exist_ok=True)`：首次运行 outdir 不存在时不再因写 `source_check.json` 失败（V2 实测踩到）。
- `all_anchored` 仍只表示**来源串**锚定；数字是独立字段，避免语义混淆。

### 1.4 共享 `assemble_result.py`

- `counts.n_panels` 从 `spec.panels` 长度得出（V2 依赖 spec 里手写 `n_panels`）。
- 新增 `roles`、`layout`、`truncated_panels`、`notes`（有截断时）。
- `status = complete` 需 `preflight.all_pass` **且** `source_check.all_anchored`；负例实测 `partial`。
- 说明：V2 诊断文档写「status 只反映 preflight」，但 V2 本地脚本实际已含 `all_anchored`（旧 `test_log.md` 的 `complete` 记录与代码不一致）；V3 以共享版为准，并在本次实测中确认 `case_pvk_negative → partial`，文档已同步。

---

## 2. 案例与夹具

| 项 | V2 | V3 |
|---|---|---|
| 主题 | 催化剂（合成演示） | **钙钛矿太阳电池湿热稳定性**（全新） |
| 正向案例 | 4（abstract/complex/single_column/dense） | 4（standard/interface/column/dense） |
| 负例 | 2（空 panels、坏来源） | 1 个完整负例（坏来源 → partial）；空 panels/坏 JSON/缺角色/坏数字放在 tests |
| works 产物 | `example_output/` 4 案 | `works/` 5 案，每案 9 文件（6 产物 + spec + material） |
| 数值来源 | 合成占位 | 合成占位，但**全部逐字写入材料**并通过数字锚定 |

新主题的版式维度更全：单行 4 列、两行 3+3、单栏竖排 `cols=1`、两行 4+4（含 5 点截断）。

---

## 3. 测试

| 项 | V2 | V3 |
|---|---|---|
| 测试脚本 | `run_tests.py` 6 用例 | `run_tests.py` 8 组、**74 checks** |
| V2 回归 | — | 4 个 V2 正向夹具在 V3 脚本上重跑，rc/panel 数/角色/文本数/`layout.cols` 全一致 |
| 非法 JSON | 未单测 | rc=2、无 traceback、不产图 |
| 空 panels | 有 | rc=2、stderr `empty`、不产图 |
| 损坏产物 | 无 | 截断 PNG → rc=1（IDAT 截断）；截断 PDF → rc=1（缺 %%EOF） |
| 多任务连续 | 无 | 3 子进程 + 同进程 3 连 `render()`，case_id/hash 不串 |
| 四要素 | 文档要求 | 正向齐全断言 + 缺结论负例（validate rc=1、partial） |
| 数字锚定 | 无 | 编造 `26.8%` → strict rc=1；非 strict 仅报告 |
| 脚本一致性 | 9/10 | 10/10（含 `run_tests` 自检） |
| 日志 | `test_output.txt` | `test_v3_output.txt`（74/74 PASS） |
| 压力测试 | V2 未跑官方 harness | `stress_harness.py` 9/9 PASS → `stress_output.txt` |

---

## 4. 文档

| 文件 | 变更 |
|---|---|
| `skill/SKILL.md` | 重写：五段必备章节（Workflow/Validation/Failure modes/Hard constraints/Budget）+ 官方资源差异表 + 标注「示例（synthetic）」的最小调用 + 退出码 + 版本 |
| `final_report.md` | 新增：文件清单、5 案实测、包体、stress、复现命令、限制 |
| `official_checklist.md` | 新增：题面逐项核对、评分维度证据映射、GitHub 项如实标 0 |
| `quality_assessment.md` | 新增：机械指标、分维度自评、V2/V3 对比、残余风险 |
| `changelog_v2_v3.md` | 本文件 |

V2 的 `README.md`、`SUBMISSION.md`、`diagnosis.md`、`acceptance_checklist.md`、`test_log.md` 未复制到 V3，其有效信息已并入上述四份报告。

---

## 5. 保留的限制（未在 V3 修复，如实声明）

1. **结构化版式，非 AI 生图**：可复现/可编辑优先，视觉表现力有限。
2. **面板溢出处理仍有限**：固定 7.5 pt、不自动换行/缩字号；`points>4` 截断（现会登记）；长要点仍可能越框。
3. **科学正确性不认证**：锚定只证明出处，不证明解读正确；演示数值为合成占位。
4. **官方隐藏案例未公开**：未运行官方 `/input/case.json`，`output_contract` 字段未核对。
5. **官方服务未实测**：`font-discovery`、`office-renderer`、`pdf-text-tool` 本地缺失，已降级并在文档标注。
6. **无 GitHub 链接**：未创建 `GITHUB_URL.txt`，不编造。

---

## 6. 关键哈希（SHA-256 前 16 位）

| 文件 | V3 哈希 | 与 Shared 一致 |
|---|---|---|
| `render_abstract.py` | `a03f0c2d110b9a59` | ✅ |
| `validate_outputs.py` | `4f089fabe7e9ea94` | ✅ |
| `verify_sources.py` | `622b2e305c9613e5` | ✅ |
| `assemble_result.py` | `c32fd4344ce609de` | ✅ |
| `fig_common.py` | `34e89d149f05eed3` | ✅ |

（完整 10 个脚本的哈希与一致性见 `tests/test_v3_output.txt` I 组 / `tests/stress_output.txt` drift 组。）

## 7. 状态

**已完成作品 / 已通过验收（本地） / 未提交。** 官方 3 个固定案例与评分未公开，本文不声称官方通过或任何官方分数。
