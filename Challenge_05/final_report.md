# CH05 Graphical Abstract — V3 最终交付报告

- 赛题：`graphical-abstract-7030fff2`（Graphical Abstract 图形摘要）
- 版本：V3（2026-12-09）
- **状态：已完成作品 / 已通过验收（本地） / 未提交**
- 未提交原因：官方 3 个固定案例与隐藏 `/input/case.json` 未公开；本地无公开 GitHub 仓库地址，故**未生成 `GITHUB_URL.txt`**（不编造链接，该项按 0 分计）。

---

## 1. 交付内容

| 目录 | 内容 | 说明 |
|---|---|---|
| `skill/` | `SKILL.md` + `scripts/`（10 个 `.py`） | 可被平台加载的 Skill；脚本与 `Shared_Skills/` **逐字节一致** |
| `works/` | 5 个本地案例（4 正向 + 1 负例）+ `build_log.txt` | 每案含 `figure.svg/png/pdf`、`provenance.json`、`preflight.json`、`source_check.json`、`result.json`，另存 `spec.json`、`material.txt` |
| `tests/` | 新夹具、V2 回归夹具、`run_tests.py`、`build_works.py`、`test_v3_output.txt`、`stress_output.txt`、`stress_ch05.json` | 真实运行日志 |
| 根目录 | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md` | 四份报告 |

### 方案一句话

从材料抽取「问题→方法→结果→结论」的 panel spec，**先做来源锚定与数字锚定回查**，再用确定性版式渲染可编辑 SVG 与 PNG/PDF，最后读真实文件做机械预检并装配 `result.json`。**结构化版式，不调用 AI 生图模型**（为保证可复现、可编辑、可回查）。

---

## 2. 五个本地案例（全部真实运行）

主题与 V2（催化剂演示）不同：**钙钛矿太阳电池湿热稳定性**。材料为 `tests/materials/pvk_base.txt` / `pvk_dense.txt`，文件头明确标注「synthetic，合成夹具，数值为示例占位值，不代表真实论文结论」。

| 案例 | panels / 版式 | verify | render | validate | result | SVG / PNG / PDF (B) |
|---|---|---|---|---|---|---|
| `case_pvk_standard` | 4 / 单行 4 列 8.5×5 in | 0（4/4 锚定，16 数字） | 0 | 0（10/10） | `complete` | 10,620 / 193,457 / 69,197 |
| `case_pvk_interface` | 6 / 两行 3+3，9×6 in | 0（6/6，20 数字） | 0 | 0（10/10） | `complete` | 15,951 / 230,889 / 76,660 |
| `case_pvk_column` | 4 / 竖排 `layout.cols=1`，3.6×9.2 in | 0（4/4，10 数字） | 0 | 0（10/10） | `complete` | 10,351 / 124,279 / 42,545 |
| `case_pvk_dense` | 8 / 两行 4+4，9×6 in | 0（8/8，29 数字） | 0 | 0（10/10） | `complete` | 20,604 / 276,096 / 90,102 |
| `case_pvk_negative` | 4 / 单行（故意坏来源） | **1**（R1 `[S9 结果]` 不在材料中） | 0 | 0（10/10） | **`partial`** | 9,261 / 138,410 / 54,151 |

要点：

- 正向 4 案的 `preflight.json` 均为 **10/10**：4 个文件存在、SVG `<text>` 数达标、四要素齐全、PNG DPI=300、PNG IEND 完整、PDF `%%EOF` 完整、无未登记截断。
- `case_pvk_dense` 的 `R2` 写了 5 条 points，渲染按 `min(4,·)` 截断为 4 条；`provenance.json` 记录 `points_total=5 / points_rendered=4 / truncated=true`，`result.json.truncated_panels` 与 `notes` 同步登记——**不是静默截断**（图面仍只显示 4 条，这是如实保留的限制）。
- 负例 `case_pvk_negative` 的来源校验 rc=1，`source_check.json` 报 `{group:panels, id:R1, problem:"source not found in material", source:"[S9 结果]"}`；图仍被渲染用于诊断，但 `result.json.status=partial`，`limits` 写明 `all_pass=True, all_anchored=False`。
- 5 案均读图确认：中文正常、无 tofu、卡片与箭头无穿板；负例版式与正式案例一致。

复现（works 全部由脚本生成，无手写产物）：

```bash
python tests/build_works.py          # rc=0，重建 works/ 并写 build_log.txt
```

---

## 3. 质量闸门（V3 新增/合并）

| 闸门 | 实现 | 本次实测 |
|---|---|---|
| 来源锚定 | `verify_sources.py` | 正向 22 个 panel 全部锚定；负例精确报出 R1 |
| 数字锚定 | `verify_sources.py --strict-numbers` | 4 个正向案共 75 个数字 token 全部命中材料（负例另 10 个也命中）；测试中编造的 `26.8%` 被 rc=1 拦截 |
| 四要素 | `validate_outputs.py`（角色别名表） | 正向全过；缺「结论」的夹具 validate rc=1 |
| 可编辑文本 | SVG `<text>` 计数 | 4 案文本数 16/31/17/42 与期望一致 |
| 导出完整性 | PNG 块结构到 IEND、PDF `%%EOF` | 截断 PNG/PDF 均 rc=1 |
| 截断登记 | provenance + result.json | `case_pvk_dense` 实测记录 |
| 机械装配 | `assemble_result.py` | `status` 由 `all_pass && all_anchored` 决定，负例 `partial` |

---

## 4. 自动化测试（tests/run_tests.py）

- 结果：**74/74 checks PASS，OVERALL PASS，rc=0**（日志 `tests/test_v3_output.txt`）。
- 覆盖：
  - **A. V2 回归**（4 个 V2 正向夹具）：四步 rc=0、panel 数/角色顺序/`layout.cols`/文本数（21/26/17/43）全部一致；
  - **B. V3 正向**（4 个新夹具）：strict-numbers、`n_panels`、`complete`、截断记录；
  - **C. 非法 JSON**：render rc=2、无 traceback、不产图；
  - **D. 空 panels**：rc=2、stderr 含 `empty`、不产图；
  - **E. 损坏产物**：截断 PNG → validate rc=1（`truncated inside chunk IDAT`）；截断 PDF → rc=1（`missing %%EOF`）；
  - **F. 多任务连续**：3 个子进程顺序跑 + 同进程 3 连 `render()`，`case_id`/`spec_sha256` 不串、无状态泄漏；
  - **G. 四要素**：正向齐全；缺结论 → validate rc=1、result=`partial`；
  - **H. 数字锚定**：`26.8%` 编造 → strict rc=1；非 strict 仅报告；
  - **I. 字节一致性**：`skill/scripts/*.py` 与 `Shared_Skills/*.py` 全部相同。

---

## 5. 压力测试（官方 `Final_Benchmark/stress_harness.py`）

命令：

```bash
python .../Final_Benchmark/stress_harness.py \
  --scripts .../Challenge_05/skill/scripts --kind abstract \
  --out .../Challenge_05/tests --label ch05 \
  --shared .../Bohrium_Final_Submission/Shared_Skills
```

结果：**9/9 PASS，rc=0**（`tests/stress_output.txt`、`stress_ch05.json`）：

| 套件 | 结果 | 耗时/详情 |
|---|---|---|
| basic / abstract_standard | PASS | rc=0，2.09 s |
| basic / abstract_long（12 panels） | PASS | rc=0，2.37 s |
| basic / abstract_crossdomain（6 panels） | PASS | rc=0，2.44 s |
| basic / abstract_incomplete（空 panels） | PASS | rc=2，1.53 s |
| malformed | PASS | rc=2，无 traceback |
| incomplete / missing_file | PASS | rc=2 |
| corrupted（截断 SVG） | PASS | validate rc=1，all_pass=false |
| multi（3 连跑） | PASS | multi0/1/2 各自 case_id 正确 |
| drift vs_shared | PASS | identical（10/10 脚本） |

---

## 6. 包体实测

| 对象 | 实测 | 平台限制 | 结论 |
|---|---|---|---|
| `skill/` 文件数 | **11**（SKILL.md + 10 脚本） | ≤ 50 | ✅ |
| `skill/` 总体积 | **72,262 B（约 70.6 KiB）** | ≤ 2,000,000 B | ✅ |
| 单文件最大 | **14,590 B**（`fig_common.py`） | ≤ 500 KB | ✅ |
| 脚本合计 | 58,798 B / 10 个 | — | ✅ |
| `works/` | 46 文件，1,409,984 B | 本地证据，非上传包 | — |
| `tests/` | 夹具 + 脚本 + 日志；运行临时目录在验收后清理 | 本地证据 | — |

`skill/` 内只有 `SKILL.md` 与脚本，**无任何正式案例产物、无 spec、无图片**。

---

## 7. 复现命令

```bash
cd Challenge_05
python tests/build_works.py          # 生成 works/（5 案，rc=0）
python tests/run_tests.py            # 74/74，rc=0，写 tests/test_v3_output.txt
python ../Final_Benchmark/stress_harness.py \
  --scripts skill/scripts --kind abstract --out tests --label ch05 \
  --shared ../Shared_Skills          # 9/9，rc=0
```

环境：Windows 10（10.0.26300），Python 3.11.9，matplotlib 3.8.2，Pillow 10.1.0（仅检查用）；CJK 字体 Microsoft YaHei / Noto Sans SC / SimHei 可用。

---

## 8. 可复现性实测

同一 `spec.json` 独立渲染两次（不同输出目录）：

- `figure.svg`、`figure.png`、`figure.pdf` **三者逐字节相同**；
- 处理方式：SVG 去掉 matplotlib 写入的时间戳并把内存地址派生的 clip-path id 重编号；PDF 去掉 `CreationDate/ModDate`；
- `provenance.json` 的 `generated_at` 按设计记录真实运行时间（会不同），但 `spec_sha256` 与 `layout` 相同。

---

## 9. 诚实声明与已知限制

1. **不是 AI 生图**：版式是结构化卡片 + 箭头，确定性与可编辑性优先，视觉表现力弱于生图模型。
2. **面板溢出仍有限**：文字固定 7.5 pt，不自动换行/缩字号；`points>4` 截断（已登记但不绘制）；超长要点仍可能横向越出面板。
3. **官方隐藏案例未公开**：未获得官方 3 个固定案例及 `output_contract` 字段定义，无法声称官方通过；本地只验证了接口与闸门。
4. **官方运行时服务未实测**：`font-discovery` / `office-renderer` / `pdf-text-tool` 本地缺失；本 Skill 用 matplotlib 字体探测替代前者，且不产 Office 文件，不依赖 `office-renderer`。
5. **数据为合成演示值**：`works/`、`tests/` 的器件数值是占位值，仅验证管线，不代表真实研究结论。
6. **未提交 / 无 GitHub URL**：`GITHUB_URL.txt` 未创建，避免编造链接。

---

## 10. 结论

V3 已完成可运行 Skill、5 个真实生成的本地案例、74 项验收检查与 9 项官方压力测试；所有产物、日志、来源映射与版本记录可复核。**本地验收通过，未提交官方平台。**
