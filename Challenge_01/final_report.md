# V3 最终测试报告 — 科研示意图生成与编辑（challenge-98e5a474）

- 报告日期：2026-12-09
- 题目：科研示意图生成与编辑 / Creating and Editing Scientific Diagrams
- 交付目录：`Bohrium_Final_Submission/Challenge_01/`
- 运行环境：Windows 10 x64；Python 3.11.9；matplotlib 3.8.2；networkx 3.4.2
- 运行方式：全部命令真实执行；`works/run_works.py`、`tests/run_tests.py`、`Final_Benchmark/stress_harness.py` 均有落盘输出
- 状态：**已完成作品 / 已通过本地验收 / 未提交**（官方隐藏案例、output_contract、截止时间未公开；未声称已提交或已获分数）

## 1. 结论摘要

| 项目 | 结果 | 证据文件 |
| --- | --- | --- |
| works 正向案例 | 3/3 `complete`，四步退出码全 0 | `works/works_manifest.json`、各 `works/case_*/run.log` |
| works 负向案例 | 1/1 `partial`，按预期失败并说明 limits | `works/case_negative_unsourced/output/result.json` |
| 源码保持编辑 | 编辑前/后均 `complete`，spec_sha256 改变 | `works/edit_demo/change_record.json` |
| V3 集成测试 | 9/9 测试组、77/77 断言通过，退出 0 | `tests/test_v3_output.txt` |
| 跨题压力测试 | 10/10 通过，退出 0 | `tests/stress_output.txt`、`tests/stress_ch01.json` |
| 上传包约束 | 15 个文件、88,738 B（约 86.6KB）、单文件最大 16,168 B、UTF-8、无 symlink | 本报告第 6 节实测 |
| 平台工具 | 本地无 `font-discovery`/`office-renderer`/`pdf-render-tool`；`renderer_available=false` | `skill/references/tool_adapters.md` |
| Harbor 实跑 | **未验证**（本地无 Harbor 容器） | — |

## 2. works/ 逐案例实测

### 2.1 case_autophagy（正向，分层 6 层）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| verify_sources | 0，`all_anchored=true` | 0，`n_checked=13`，`n_problems=0` | 0 |
| render_schematic | 0，产出 SVG/PNG/PDF/provenance | 0，7 实体/6 关系 | 0 |
| validate_outputs | 0，`all_pass=true` | 0，10 项检查全过（SVG `<text>` 13≥13，PNG 300 DPI，IEND/%%EOF 完整） | 0 |
| assemble_result | 0，`status=complete` | 0，`case_id=case_autophagy_v3` | 0 |

布局：6 个不同 x、3 个不同 y，最小节点框间距 0.1417 in，无节点越界。
结论：**通过**。图面覆盖 AMPK/mTORC1→ULK1→VPS34→PI3P→WIPI2→LC3-II 的激活与抑制关系，图例 5 项。

### 2.2 case_circadian（正向，有环负反馈；V2 回归对象）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| verify_sources | 0，`all_anchored=true` | 0，`n_checked=11`，`n_problems=0` | 0 |
| render_schematic | 0 | 0，5 实体/6 关系 | 0 |
| validate_outputs | 0，`all_pass=true` | 0，10 项检查全过 | 0 |
| assemble_result | 0，`status=complete` | 0 | 0 |

布局：5 个不同 x、5 个不同 y（**不再是 V2 的单列退化**），真实 SVG 节点坐标同样 5/5。
已知缺陷：spring 布局把 `clock`（y=0.12）、`cry1`（x=0.12）、`nucleus`（x=7.88,y=5.88）
放在画布边缘，3 个节点框被裁切；图例可能与 `clock` 重叠。该缺陷已记录在
`works_manifest.json.layout.boxes_out_of_canvas` 与 `quality_assessment.md`。
结论：**功能通过，版式有已知缺陷**。

### 2.3 case_er_stress（正向，UPR 三分支）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| verify_sources | 0，`all_anchored=true` | 0，`n_checked=18`，`n_problems=0` | 0 |
| render_schematic | 0 | 0，9 实体/9 关系 | 0 |
| validate_outputs | 0，`all_pass=true` | 0，10 项检查全过 | 0 |
| assemble_result | 0，`status=complete` | 0 | 0 |

布局：5 层、5 个不同 x、5 个不同 y，最小框间距 0.707 in，无越界。
结论：**通过**。三分支（PERK→ATF4→CHOP→凋亡；ATF6→分子伴侣；IRE1→XBP1s→分子伴侣）方向正确。

### 2.4 case_negative_unsourced（负向）

| 项 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| verify_sources | 1，报告 `missing/UNSPECIFIED source` | 1，`enzyme_y` 被报告，`all_anchored=false` | 1 |
| render_schematic | 0（仍产出图，供人工检查） | 0 | 0 |
| validate_outputs | 1，`all_pass=false` | 1，失败项 `no UNSPECIFIED entity source`（measured=1） | 1 |
| assemble_result | 0，`status=partial` | 0，带 `limits="status is partial: all_pass=False, all_anchored=False"` | 0 |

结论：**通过**。失败被识别、被记录、未被伪装成 complete。

### 2.5 编辑演示（source-preserving edit）

| 项 | 编辑前 | 编辑后 |
| --- | --- | --- |
| spec_sha256 | `fbc32bd53460ecba…3942ab36` | `fcb66114f3f2d7f5…a8076620` |
| 实体/关系 | 3/3（`per2→clock inhibits`） | 5/6（插入 `PER2–CRY1`、`细胞核`，抑制改由复合物执行） |
| 四步退出码 | 0/0/0/0 | 0/0/0/0 |
| status | complete | complete |

`works/edit_demo/change_record.json` 记录增删项与理由；新增 source 均可在
`works/edit_demo/material.txt` 原文中找到。结论：**通过**。

## 3. tests/ 逐项实测

| # | 测试组 | 断言数 | 预期 | 实际 | 结论 |
| --- | --- | --- | --- | --- | --- |
| 1 | positive_t_autophagy | 12 | 四步 0、complete、7 交付物、布局 6×3 | 全部成立 | 通过 |
| 2 | positive_t_er_stress | 12 | 四步 0、complete、布局 5×5 | 全部成立 | 通过 |
| 3 | regression_cycle_layout（V2 回归） | 6 | 有环；四步 0；computed 与 SVG 均 ≥2×2；sha≠V2 | computed 5×5、SVG 5×5；sha `55163ddd…` ≠ V2 `7b378422…` | 通过 |
| 4 | negative_unspecified_source | 7 | verify=1、validate=1、partial+limits | 全部成立 | 通过 |
| 5 | malformed_json | 12 | 四个脚本均退出 2、无 traceback、有 ERROR | 4×3 全部成立 | 通过 |
| 6 | incomplete_missing_entities | 4 | render=2、报 `entities is empty`、无产物 | 全部成立 | 通过 |
| 7 | corrupted_artifacts | 8 | 截断 SVG/PNG/PDF → validate=1、all_pass=false、对应检查失败 | 三种截断均成立 | 通过 |
| 8 | multi_task_sequential | 13 | 3 案例顺序执行互不污染（子进程 + 同进程 3 次 render） | case_id/sha 各自绑定，无标题泄漏 | 通过 |
| 9 | package_integrity | 3 | 10 个脚本、与打包快照逐字节一致 | 10/10 一致 | 通过 |

合计：**9/9 测试组、77/77 断言通过，`run_tests.py` 退出码 0**。
原始输出：`tests/test_v3_output.txt`（JSON 汇总，含每组断言明细）。

## 4. 跨题压力测试（独立测试工程角色）

命令（真实执行）：

```bash
python .../Bohrium_Final_Submission/Final_Benchmark/stress_harness.py \
  --scripts .../Challenge_01/skill/scripts --kind figure \
  --out .../Challenge_01/tests --label ch01 \
  --shared .../Bohrium_Final_Submission/Shared_Skills
```

结果：**10/10 PASS，退出码 0**（`tests/stress_output.txt`、`tests/stress_ch01.json`）。

| 套件 | 结果 | 细节 |
| --- | --- | --- |
| basic/figure_standard | PASS | rc=0，1.43s |
| basic/figure_long（40 实体） | PASS | rc=0，1.65s |
| basic/figure_crossdomain（8 实体 CJK，反应釜/冷凝器/真空泵…） | PASS | rc=0，1.53s |
| basic/figure_incomplete（缺 entities） | PASS | rc=2，报 `spec.entities is empty` |
| malformed（非法 JSON） | PASS | rc=2，无 traceback |
| incomplete/missing_file | PASS | rc=2，无 traceback |
| corrupted（截断 SVG） | PASS | validate rc=1，`all_pass=False` |
| multi（3 次顺序） | PASS | multi0→multi0、multi1→multi1、multi2→multi2 |
| drift（对比 Shared_Skills） | PASS | 10 个 .py 全部 identical |
| sharedmod（改共享常量） | PASS | 新颜色 `#FF00FF` 进入 SVG |

注：drift 检查依赖运行时刻的 `Shared_Skills` 快照；本次运行前后脚本哈希一致。

## 5. V2 回归与 V3 新增

**V2 回归**

- 有环布局：V2 曾把所有节点放在同一层（单列）。V3 的 `case_circadian` 计算坐标与
  真实 SVG 均为 5 个不同 x、5 个不同 y，测试 `regression_cycle_layout` 断言通过。
- `result.json` 脚本化、source 锚定、退出码 2 行为均保留并在 V3 测试中复验。

**V3 新增**

- 3 个全新正向夹具（自噬、昼夜节律、UPR）+ 1 个新负例；实体名、材料、案例 id
  与 V2 完全不同，6 个 spec_sha256 全部不同（见第 6 节）。
- `works/edit_demo/`：源码保持的"插入复合物"编辑，前后两版都由同一渲染器重绘。
- 测试覆盖：截断 PNG（IEND）与截断 PDF（%%EOF）的结构检查；同进程 3 次 render
  的状态泄漏检查；打包哈希快照。
- 平台工具适配说明：`font-discovery` / `pdf-render-tool` / `office-renderer` 的
  使用与缺失处置；本地如实标 `renderer_available=false`。

## 6. 夹具哈希与上传包实测

### 6.1 spec_sha256（V3 vs V2）

| 版本 | 夹具 | spec_sha256 |
| --- | --- | --- |
| V2 | case_standard | `f69a357ccb0b3fd5b877361b3cb8ee37a6eb3bcbba76e7a7c2a4bf63a01ff642` |
| V2 | case_complex | `37837aa4ab38105571c365d864e73ac31f4f9fdaea52c01a72cffbf6ca4039f7` |
| V2 | case_cycle_small | `7b37842253dbc9bedb8d19efb1a0829a9c9b24dfcc747491b4f56eb8620bbf1f` |
| V2 | case_deep | `cc40c1ee141fb98a18e7cda3a76a55ef4eddd2c6391f7e53b78db5e15845a785` |
| V2 | case_bad | `7b0b2e9cae34174b4ab8e26c6743c6ab4226f84667e650d292b84cf25d9cc1e0` |
| V2 | case_bad_source | `03a7b00735d600489543360727ac3e5771238251d12f0d1223411c82fe9d1b5d` |
| V3 | case_autophagy_v3 | `489d980fab5b6fb816a61694c7d9e60b10826a23a274975289e4f613e9cefd0a` |
| V3 | case_circadian_v3 | `c4472749f803586049f17deb28fc72c69604205adc20bf78cb9915954c94f33a` |
| V3 | case_er_stress_v3 | `b5668b5e7393953a0467f078e944bdaf9bf79d416a9c7164e020498b80286f73` |
| V3 | case_negative_unsourced_v3 | `93bcf22f5a4f7e689ed477767963749a3f939c1ac43d1682da5738e7457cfa3a` |
| V3 | edit before | `fbc32bd53460ecba0060d63ab3f184ed5b6c3acb6b317b1c4484f0dd3942ab36` |
| V3 | edit after | `fcb66114f3f2d7f5da9b68f67009bb75da3ffb486a6c9f92a27fe997a8076620` |

V3 与 V2 无任何相同哈希。

### 6.2 上传包（skill/）

| 约束 | 要求 | 实测 | 结论 |
| --- | --- | --- | --- |
| 文件数 | ≤50 | 15（SKILL.md + 10 .py + 3 references + GITHUB_URL.txt） | 通过 |
| 单文件 | ≤500KB | 最大 `SKILL.md` 16,168 B | 通过 |
| 合计 | ≤2MB | 88,738 B（约 86.6 KiB） | 通过 |
| 编码 | UTF-8 文本 | 15/15 以严格 UTF-8 解码通过 | 通过 |
| symlink | 无 | 0 个 reparse point | 通过 |

> 实测时间：2026-12-09 15:22；15 个文件的完整列表见 `skill/` 目录。

### 6.3 交付文件清单

| 位置 | 文件数 | 字节数 | 关键内容 |
| --- | --- | --- | --- |
| `skill/` | 15 | 88,738 | `SKILL.md`、`scripts/*.py`（10）、`references/{interface,tool_adapters,environment}.md`、`GITHUB_URL.txt` |
| `works/` | 72 | 约 1.04MB | 4 案例 ×（input 3 + env_probe + output 7 + run.log 1）+ edit_demo（before/after 各 8 + material + change_record）+ `run_works.py`、`works_manifest.json`、`README.md`、`works_run_output.txt` |
| `tests/` | 16 | 51,589 | `run_tests.py`、`fixtures/`（10）、`shared_hashes.json`、`test_v3_output.txt`、`stress_output.txt`、`stress_ch01.json`、`_build_fixtures.py` |
| 根目录 | 5 | 约 44KB | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md`、`GITHUB_URL.txt` |

`works/` 与 `tests/` 不进入上传包；上传包只含 `skill/` 的 15 个文本文件。

## 7. 未验证 / 无法验证

1. **Harbor 实跑**：未在官方 Linux 容器内执行；`/input`、`/app/work`、`/app/output`
   路径与依赖（matplotlib/networkx/CJK 字体）未在容器验证。
2. **官方隐藏案例**：3 个固定案例内容未知；本报告的 3 个正向案例是自编夹具，
   不能代表隐藏案例得分。
3. **output_contract**：官方字段未公开；`result.json` 的 `output_contract` 只是
   从本地 `case.json` 原样透传，字段不保证与官方一致。
4. **平台工具**：本地无 `font-discovery`、`office-renderer`、`pdf-render-tool`，
   未生成平台预览；`renderer_available=false` 是事实记录。
5. **有环图版式**：3 个节点越界、箭头端点被节点框遮挡（见 2.2），未修复，因为
   V3 要求共享脚本逐字节复制。
6. **GitHub 链接**：`GITHUB_URL.txt` 为占位符，需用户提供真实公开 URL。

## 8. 状态标记

- 已完成作品：**是**（`skill/` + `works/` + `tests/` + 四份报告）
- 已通过验收（本地）：**是**（works 4/4、tests 9/9、stress 10/10）
- 已提交：**否**
- 已获分数：**否**（无官方评分数据，未虚构）
