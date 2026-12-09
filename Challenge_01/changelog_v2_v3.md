# V2 → V3 变更记录（Challenge_01）

对比对象：

- V2：`Bohrium_Round2/Challenge_01/`（`SKILL.md`、`scripts/`、`tests/`、`example_output/`）
- V3：`Bohrium_Final_Submission/Challenge_01/`（`skill/`、`works/`、`tests/`、四份报告）

V3 的图稿全部由 `works/run_works.py` 重新执行生成，**没有任何 V2 图稿被改名或复制**。

## 1. 交付结构变化

| 项 | V2 | V3 |
| --- | --- | --- |
| Skill 上传包 | Challenge_01 根目录（SKILL.md + scripts + tests + example_output 混在一起） | 独立 `skill/`：`SKILL.md` + `scripts/`（10 个 .py）+ `references/`（3 个 .md）+ `GITHUB_URL.txt` |
| 正式产物 | `example_output/` 4 个案例，曾被当作 Skill 的一部分 | 移到 `works/`，**不进入上传包**；3 正向 + 1 负向 + 1 编辑演示 |
| 测试 | `tests/` 6 案例 + `test_output.txt` | `tests/` 9 个测试组、77 条断言 + `test_v3_output.txt` + 跨题 `stress_output.txt` / `stress_ch01.json` |
| 报告 | `README.md`、`SUBMISSION.md`、`acceptance_checklist.md`、`test_log.md` | `final_report.md`、`official_checklist.md`、`quality_assessment.md`、`changelog_v2_v3.md` |
| 路径契约 | 本地把 `/app/work` 与 `/app/output` 合并 | 明确 `input/`（模拟 /input + /app/work）与 `output/`（模拟 /app/output）分离 |
| SKILL.md 大小 | 7,032 B | 16,168 B（新增平台工具、失败模式、硬约束、预算、synthetic 示例） |

## 2. SKILL.md 变更

新增/改写：

1. **frontmatter**：`name: scientific-schematic-renderer`（小写连字符），description
   扩写用途、适用与不适用边界。
2. **Workflow 由 7 步改为 8 步**，与官方契约对齐：
   读 `/input/case.json` + `task.md` → 探测 `environment/resources.yaml` 与字体/渲染工具 →
   抽取写 `/app/work/spec.json` + `source_material.txt` → `verify_sources` →
   `render_schematic` → `validate_outputs` → `assemble_result` → 交付前自检。
3. **平台工具适配**：明确 `font-discovery` 查 CJK 字体、`pdf-render-tool`/`office-renderer`
   出预览；工具缺失时 `renderer_available=false`，**不得声称已渲染**。
4. **Validation**：脚本机械检查（all_anchored、all_pass、spec_sha256、PNG IEND、
   PDF %%EOF）+ 人工科学复核 + 已知限制（有环图边缘裁切、箭头遮挡、字体）。
5. **Failure modes**：14 行"症状→动作"，覆盖非法 JSON 退 2、缺字段退 2、
   缺来源退 1、source 不在材料、数字未锚定、字体缺失、PNG/PDF 截断、平台工具缺失、
   partial 处置。
6. **Hard constraints**：不编造实体/关系/方向/数值、位图不冒充矢量、确定性、
   可追溯、result.json 禁手填、不提交预制答案、不虚构平台状态、包体与预算约束。
7. **Budget**：64 请求 / 900 秒 / 16384 token。
8. **最小调用示例**：合成 2 实体 spec + 5 条命令 + 节选 result.json，逐字标注
   「示例（synthetic，非正式案例结果）」。

删除：V2 中"把 `/app/work/source_check.json` 复制到 `/app/output`"的临时说明改为正式步骤；
不再在 Skill 内引用 `example_output/`。

## 3. 脚本变化（10 个 .py）

V3 的 10 个脚本从 `Bohrium_Final_Submission/Shared_Skills/` 逐字节复制，SHA-256 与
`tests/shared_hashes.json` 一致；未做任何本地修改。相较于 V2 `scripts/`，共享模块
本身有以下增强（由共享模块维护者完成，非本题单独改动）：

| 脚本 | 变化 | 对本题的影响 |
| --- | --- | --- |
| `fig_common.py` | 新增 `png_integrity()`（签名/块长度/IEND）与 `pdf_integrity()`（%PDF/%%EOF）；保留有环图 `seed=42` spring 布局与 CJK 字体顺序 | 能发现"DPI 可读但文件截断"的假成功 |
| `validate_outputs.py` | figure/abstract 增加 PNG 结构完整、PDF 结构完整检查 | 截断 PNG/PDF 现在会被拦截（V2 只查 DPI） |
| `verify_sources.py` | 增加 panels `points` 数字锚定（`--strict-numbers`）；写文件前 `os.makedirs` | 定量图可拦截材料外数字 |
| `assemble_result.py` | 增加 `roles`、`layout`、`truncated_panels` 透传；counts 兼容 panels | result.json 字段更完整，仍不手填 |
| 其余 6 个 | 与 V2 行为一致 | 本题只用 `render_schematic` 路径 |

脚本哈希（前 16 位，完整值见 `tests/shared_hashes.json`）：

| 脚本 | SHA-256 前缀 |
| --- | --- |
| assemble_result.py | `c32fd4344ce609de` |
| build_pptx.py | `ca460ca4a19fb761` |
| extract_pdf.py | `6f980a8f94e7356a` |
| fig_common.py | `34e89d149f05eed3` |
| inspect_template.py | `4e2be52023bc57d2` |
| render_abstract.py | `a03f0c2d110b9a59` |
| render_chart.py | `73f7600775c8b31e` |
| render_schematic.py | `3bf3a7980eba2e25` |
| validate_outputs.py | `4f089fabe7e9ea94` |
| verify_sources.py | `622b2e305c9613e5` |

> `render_abstract.py` 与其他共享脚本可能被并行任务继续更新；打包快照以
> `tests/shared_hashes.json` 为准，交付前会再同步一次。

## 4. 夹具（fixtures）变化

### 4.1 命名与内容

| V2 | V3 works | 主题 | 实体命名变化 |
| --- | --- | --- | --- |
| case_standard（配体 L/受体 R/下游信号 S） | case_autophagy | 自噬起始 | AMPK / mTORC1 / ULK1 复合物 / VPS34 复合物 / PI3P / WIPI2 / LC3-II |
| case_complex（配体/受体/激酶/转录因子/核/磷酸酶） | case_circadian | 昼夜节律负反馈 | CLOCK/BMAL1 / PER2 / CRY1 / PER2–CRY1 / 细胞核 |
| case_deep（蛋白 E1–E5 线性 5 层） | case_er_stress | 内质网应激 UPR 三分支 | 内质网应激 / PERK / ATF6 / IRE1 / ATF4 / XBP1s / 分子伴侣 / CHOP / 细胞凋亡 |
| case_bad（关系引用不存在实体） | case_negative_unsourced | 负例：source=UNSPECIFIED | 化合物 X / 酶 Y / 底物 Z |
| case_bad_source（实体 source=UNSPECIFIED） | （负例合并到上一条） | — | — |
| case_cycle_small（蛋白 A/B/C 三节点环） | （回归由 case_circadian 承担） | — | — |

### 4.2 spec_sha256 变化

V2（6 个）：

| 夹具 | spec_sha256 |
| --- | --- |
| case_standard | `f69a357ccb0b3fd5b877361b3cb8ee37a6eb3bcbba76e7a7c2a4bf63a01ff642` |
| case_complex | `37837aa4ab38105571c365d864e73ac31f4f9fdaea52c01a72cffbf6ca4039f7` |
| case_cycle_small | `7b37842253dbc9bedb8d19efb1a0829a9c9b24dfcc747491b4f56eb8620bbf1f` |
| case_deep | `cc40c1ee141fb98a18e7cda3a76a55ef4eddd2c6391f7e53b78db5e15845a785` |
| case_bad | `7b0b2e9cae34174b4ab8e26c6743c6ab4226f84667e650d292b84cf25d9cc1e0` |
| case_bad_source | `03a7b00735d600489543360727ac3e5771238251d12f0d1223411c82fe9d1b5d` |

V3（works，4 个 + 编辑 2 个）：

| 夹具 | spec_sha256 |
| --- | --- |
| case_autophagy_v3 | `489d980fab5b6fb816a61694c7d9e60b10826a23a274975289e4f613e9cefd0a` |
| case_circadian_v3 | `c4472749f803586049f17deb28fc72c69604205adc20bf78cb9915954c94f33a` |
| case_er_stress_v3 | `b5668b5e7393953a0467f078e944bdaf9bf79d416a9c7164e020498b80286f73` |
| case_negative_unsourced_v3 | `93bcf22f5a4f7e689ed477767963749a3f939c1ac43d1682da5738e7457cfa3a` |
| edit before | `fbc32bd53460ecba0060d63ab3f184ed5b6c3acb6b317b1c4484f0dd3942ab36` |
| edit after | `fcb66114f3f2d7f5da9b68f67009bb75da3ffb486a6c9f92a27fe997a8076620` |

V3 的 6 个哈希与 V2 的 6 个**无一相同**；`tests/fixtures/` 的 `t_*` 夹具是在 works
spec 上改 `case_id` 后另存，哈希也全部不同（见 `tests/test_v3_output.txt` 的
`spec_sha256` 字段）。

## 5. 测试变化

| 项 | V2 | V3 |
| --- | --- | --- |
| 案例数 | 6（4 正向 + 2 负向） | 9 个测试组：2 正向集成 + 1 有环回归 + 1 负向 + 1 非法 JSON + 1 缺字段 + 1 损坏产物 + 1 多任务 + 1 包完整性 |
| 断言数 | 未统计（脚本内逐条 assert） | 77 条，全部通过 |
| 非法 JSON | 只测 render 退 2 | 四个脚本都测：退 2 + 无 traceback + 有 ERROR |
| 损坏产物 | 仅截断 SVG | 截断 SVG、PNG（IEND）、PDF（%%EOF）三种 |
| 多任务 | 无 | 3 案例顺序 + 同进程 3 次 `render()`，断言 case_id/sha 不串 |
| 打包完整性 | 无 | 10 个脚本 vs `shared_hashes.json` 快照 |
| 压力测试 | 无 | `stress_harness.py` 10/10（40 实体、跨领域、共享常量、drift） |
| 输出 | `tests/test_output.txt` | `tests/test_v3_output.txt`（JSON，含每条断言明细）+ `tests/stress_output.txt` |

## 6. works 产物变化

| 项 | V2 example_output | V3 works |
| --- | --- | --- |
| 案例 | 4 正向（standard/complex/deep/cycle_small） | 3 正向 + 1 负向 |
| 每案例文件 | 7 件（含 result） | 7 件（figure.svg/png/pdf、provenance、preflight、source_check、result）+ run.log + input/ |
| result.json | assemble 早期版本 | 新版 assemble：含 `roles`、`layout`、`truncated_panels`、`source_anchoring`、`limits` |
| 编辑演示 | 无 | `edit_demo/`：before/after 两版 + `change_record.json` |
| 清单 | 无 | `works_manifest.json`：退出码、spec_sha256、每个产物 SHA-256、布局指标（distinct_x/y、最小框间距、越界节点） |

## 7. 未改变/未修复

1. **有环图边缘裁切**：spring 布局把极端节点放在 0.12 in 内边距处，节点框半宽可达
   0.95 in，仍会越界；V3 未改共享脚本，故 `case_circadian` 有 3 个节点越界。
2. **箭头端点遮挡**：边在距中心 0.34 in 处截断，节点框会盖住端点。
3. **Harbor 未实跑**、**平台工具未调用**、**官方 output_contract 未知**、
   **GitHub URL 未提供**：与 V2 相同的诚实缺口。

## 8. 复现

```bash
# 重跑 works（会先删除旧产物再生成）
python Challenge_01/works/run_works.py

# V3 测试（9 组 / 77 断言）
python Challenge_01/tests/run_tests.py > Challenge_01/tests/test_v3_output.txt

# 跨题压力（10 项）
python Bohrium_Final_Submission/Final_Benchmark/stress_harness.py \
  --scripts Challenge_01/skill/scripts --kind figure \
  --out Challenge_01/tests --label ch01 \
  --shared Bohrium_Final_Submission/Shared_Skills
```
