# Challenge 03（challenge-83d4f050）V3 最终交付报告

**状态：已完成作品 / 已通过验收（本地）/ 未提交**

- 已完成作品：Skill 本体、4 个运行案例（3 正 + 1 负）、17 项本地回归、10 项跨题压力测试、4 份报告。
- 已通过验收（本地）：`python tests/run_tests.py` → **17/17 PASS**（2026-12-09 07:24:25–07:25:00 UTC，
  总耗时 32.2 s）；`stress_harness.py` → **10/10 PASS**（含 drift 与 sharedmod）。
- 未提交：未上传平台，**没有 GitHub 公开链接**（不编造 `GITHUB_URL`）；官方 3 个隐藏案例与
  `output_contract` 字段未公开，未运行。

交付根目录：`Bohrium_Final_Submission/Challenge_03/`

```text
Challenge_03/
├── skill/                     # 只放规则、脚本、参考文档；无正式产物
│   ├── SKILL.md               # Workflow / Validation / Failure modes / Hard constraints / Budget
│   ├── render_mechanism.py    # render_schematic.render 的调用时包装器（有环边距 + 边框裁剪）
│   ├── scripts/               # Shared_Skills 10 个 .py 的逐字节副本
│   └── references/            # 关系语法、最小示例（示例（synthetic））、包清单
├── works/                     # 4 个运行案例（新夹具）
│   ├── case_tgfb_smad/        # 7 实体 / 6 关系，线性 + 抑制
│   ├── case_jak_stat_feedback/# 5 实体 / 5 关系，负反馈环
│   ├── case_nrf2_keap1/       # 7 实体 / 6 关系，多区室（扁平图 + 转运边）
│   ├── case_reject_missing_entity/  # 负例：关系引用缺失实体
│   ├── README.md
│   └── SOURCE_VERIFICATION.md
├── tests/
│   ├── run_tests.py           # 17 项回归
│   ├── test_v3_output.txt     # 实测输出
│   ├── test_v3_summary.json   # 机读汇总
│   ├── stress_output.txt      # 压力测试原始输出
│   ├── stress_ch03.json       # 压力测试机读结果
│   ├── cases/                 # V3 新夹具（json + material）
│   └── legacy_v2/             # V2 四个夹具（逐字节复制，用于回归）
├── final_report.md
├── official_checklist.md
├── quality_assessment.md
└── changelog_v2_v3.md
```

## 1. 方法（实际执行的管线）

每个案例严格按 `SKILL.md` 的 Workflow 执行，四步各有独立退出码与产物：

1. `scripts/verify_sources.py`：逐实体/逐边检查 `source` 非空且能在 `source_material.txt` 中
   锚定（去空白子串匹配），写 `source_check.json`；`all_anchored=false` 时停止，不渲染。
2. `render_schematic.py`（有环时经 `render_mechanism.py` 调用）：布局（DAG 分层 /
   有环 spring seed=42）、画边、画节点、画图例，导出 SVG（`svg.fonttype=none`，文字可编辑）、
   PNG（300 DPI，含 pHYs）、PDF（矢量），写 `provenance.json`。
3. `scripts/validate_outputs.py --kind figure`：10 项机械检查（文件存在、SVG `<text>` 数、
   PNG DPI、PNG IEND、PDF %%EOF、provenance 覆盖、无 UNSPECIFIED），写 `preflight.json`。
4. `scripts/assemble_result.py`：只依据 preflight 与 source_check 组装 `result.json`
   （`status=complete|partial`，含 `files`、`counts`、`layout`、`verification`、
   `source_anchoring`、`limits`），不手填。

`render_mechanism.py` 是本地扩展（不改共享脚本）：共享 `fig_common.positions()` 的有环
spring 分支只留 0.12 in 边距，且 `draw_edge()` 固定 `trim=0.34 in`（小于宽节点半宽，
箭头/抑制短杠会被节点框盖住）。包装器在调用时把有环坐标重映射到「标签感知」的边距内，
并把边裁剪到节点框边界；DAG 与其余绘制逻辑完全走共享代码。`scripts/` 的 10 个 `.py`
与 `Shared_Skills` 逐字节一致（sha256 见 `skill/references/package_manifest.md`）。

## 2. 每案例实测（全部由 `tests/run_tests.py` 真实运行）

| 案例 | 实体/关系 | SVG `<text>` | preflight | source_check | result | 布局 | 产物大小（svg/png/pdf） |
|---|---:|---:|---|---|---|---|---|
| `case_tgfb_smad` | 7 / 6 | 12 | 10/10 pass | 13/13 锚定 | complete | DAG，span 10.30×2.68，min_dist 2.06，穿节点 0 | 13,095 / 182,426 / 37,617 B |
| `case_jak_stat_feedback` | 5 / 5 | 10 | 10/10 pass | 10/10 锚定 | complete | 有环，span 7.48×4.70，min_dist 3.69，穿节点 0 | 11,215 / 196,397 / 33,088 B |
| `case_nrf2_keap1` | 7 / 6 | 13 | 10/10 pass | 13/13 锚定 | complete | DAG，span 6.57×3.31，min_dist 1.65，穿节点 0 | 14,500 / 210,082 / 47,634 B |
| `case_reject_missing_entity` | 2 / 2（1 条引用缺失） | — | 0/10（无产物） | 4/4 锚定 | **partial** | 渲染前拒绝（rc=2） | 仅 6 个文本文件 |

`case_reject_missing_entity` 的实测拒绝链：语义自检报
`relationship[0] from='PROT_CUL3' 引用了缺失实体` → `render_mechanism.py` 退出码 2，
stderr 为 `relationship references unknown entity id: 'PROT_CUL3'`，未生成任何图 →
`validate_outputs.py` 退出码 1（10 项全 fail）→ `assemble_result.py` 写
`status="partial"`、`limits="status is partial: all_pass=False, all_anchored=True"`。
输入、来源检查、preflight、result 全部保留，失败可复核。

每案例目录另含 `spec.json`、`source_material.txt`、`run.log`（四条命令 + 退出码 +
spec sha256 + 锚定统计），`provenance.json` 逐元素记录来源与 `spec_sha256`。

来源核对：UniProt 18 个条目（P01137/P37173/P36897/Q15796/P84022/Q13485/P12755/O95863/
P01579/P15260/P23458/P42224/O15524/Q14145/Q13618/Q16236/P09601/P15559）经
`rest.uniprot.org` 核对；KEGG `hsa04350`/`hsa04630`、Reactome `R-HSA-9755511`、
GO `GO:0005634`/`GO:0034599` 均于 2026-12-09 联网核对（记录见
`works/SOURCE_VERIFICATION.md`）。**未使用 DOI，未编造标识符。**

## 3. 测试：`tests/run_tests.py` 17/17

| ID | 覆盖点 | 结果 | 关键实测 |
|---|---|---|---|
| T01–T04 | V2 夹具回归（mechanism / pathway / **feedback** / multi_compartment） | 4/4 PASS | 4 个案例全部 complete；feedback `has_cycle=true`、min_dist 2.72、穿节点 0 |
| T05–T07 | V3 新夹具端到端（TGF-β / JAK-STAT / NRF2） | 3/3 PASS | 见本文第 2 节表 |
| T08 | 非法 JSON | PASS | render_mechanism / render_schematic / validate_outputs 均 rc=2，stderr 无 Traceback |
| T09 | 缺 entities | PASS | 语义 13 条 issue；render rc=2，`spec.entities is empty` |
| T10 | 关系引用缺失实体（works 负例） | PASS | rc=2，无图，preflight false，status partial |
| T11 | 损坏产物（截断 SVG / 截断 PDF） | PASS | validate 均 rc=1、all_pass=false（分别命中 `<text>` 与 `%%EOF`） |
| T12 | 多任务连续（同进程 3 次渲染） | PASS | 3 个 provenance.case_id 各自正确，无状态泄漏 |
| T13 | 抑制/激活/转运语义区分 | PASS | 5 种 type 指纹互异（颜色+线型+端点），5 种颜色均出现在 SVG，legend=types |
| T14 | 来源不可追溯 | PASS | verify rc=1、all_anchored=false、未渲染 |
| T15 | 包体约束 | PASS | 16 文件 / 最大 20,202 B / 合计 93,137 B / 无 symlink / 全 UTF-8 / 无二进制 |
| T16 | 可复现 | PASS | 归一化 `<dc:date>` 与随机 clip/marker id 后，两次 SVG 完全一致 |
| T17 | 改标签重导（source-preserving edit） | PASS | `SNAI1 靶基因`→`靶基因（已编辑）` 传播到 SVG，旧文本消失，PNG/PDF 重生成，spec_sha256 变化 |

测试输出：`tests/test_v3_output.txt`（含每案例 10 项 preflight 的 required/measured 明细）；
机读汇总：`tests/test_v3_summary.json`。

## 4. 压力测试：`stress_harness.py` 10/10

命令（真实运行，原始输出 `tests/stress_output.txt`，机读 `tests/stress_ch03.json`）：

```bash
python Bohrium_Final_Submission/Final_Benchmark/stress_harness.py \
  --scripts Bohrium_Final_Submission/Challenge_03/skill/scripts \
  --kind figure \
  --out Bohrium_Final_Submission/Challenge_03/tests \
  --label ch03 \
  --shared Bohrium_Final_Submission/Shared_Skills
```

| 套件 | 结果 | 实测 |
|---|---|---|
| basic（standard 3 节点 / long 40 节点 / crossdomain 8 节点） | 3/3 | rc=0，1.5–2.4 s/次，均生成 svg/png/provenance |
| incomplete（缺 entities） | PASS | rc=2 |
| malformed（非法 JSON） | PASS | rc=2，无 traceback |
| incomplete（文件不存在） | PASS | rc=2，无 traceback |
| corrupted（截断 SVG） | PASS | validate rc=1，all_pass=false |
| multi（3 次连续） | PASS | case_id 各自匹配 |
| drift（vs Shared_Skills） | PASS | 10 个脚本 identical |
| sharedmod（改 `#2e7d32`→`#FF00FF`） | PASS | 新颜色进入 SVG |
| **合计** | **10/10** | `SUMMARY ch03 (figure): 10/10` |

说明：40 节点长图能跑通（rc=0），但固定网格布局下必然拥挤；这是共享渲染器的已知限制，
不作为可读性达标的证据。

## 5. 包体实测（skill/）

| 约束（Harbor contract） | 上限 | 实测 | 结论 |
|---|---|---|---|
| 文件数 | ≤ 50 | **16** | 通过 |
| 单文件 | ≤ 500 KB | **20,202 B**（SKILL.md） | 通过 |
| 合计 | ≤ 2 MB | **93,137 B（91.0 KB）** | 通过 |
| 编码 | UTF-8 文本 | 16/16 可解码，无二进制 | 通过 |
| 符号链接 | 0 | 0 | 通过 |
| 正式产物 | 不进 skill/ | 无 png/pdf/svg/pptx | 通过 |

组成部分：`SKILL.md`（20,202 B）、`render_mechanism.py`（5,264 B）、`scripts/` 10 个
（58,798 B）、`references/` 4 个（8,873 B，含本清单）。sha256 见
`skill/references/package_manifest.md`。

## 6. 环境、依赖与官方工具（如实标注）

- 本地：Python 3.11.9，matplotlib 3.8.2，networkx 3.4.2，Windows 10.0.26300。
- 字体：`font_manager` 枚举到 Microsoft YaHei / SimHei / Noto Sans SC；中文标签在 SVG/PNG/PDF
  中均正常（SVG 保留 `<text>`，PDF 为矢量嵌入）。
- 官方 `resources` 列出的 `font-discovery` 与 `office-renderer`：**本地不存在**。本 Skill 不调用
  这两个工具名；字体用 `font_manager` 枚举，导出用 matplotlib 直接生成 SVG/PNG/PDF，不依赖
  Office，因此本地不需要 `office-renderer`。若官方环境提供它们，可用于复核字体与 PDF 预览。
- 未使用 `pdf-text-tool`/`ocr-tool`：输入是文本材料，不是 PDF。

## 7. 诚实限制（未做到/不能证明的部分）

1. **官方 3 个隐藏案例未运行**：平台案例内容与 `output_contract` 字段未公开；本报告的所有
   数字来自 V3 新夹具与 V2 夹具，不代表官方案例得分。
2. **没有基线对照**：未运行“不加载 Skill 的基础 Agent”同输入对照，因此不能量化使用增益；
   `quality_assessment.md` 只列可核验证据与缺证据。
3. **命名归一无词典**：`SKILL.md` 只给书写规则（HGNC 大写、UniProt 名、物种前缀、类别标注），
   没有内置同义词/旧名表；`verify_sources.py` 只证明来源锚定，不证明命名官方性。
4. **区室是扁平图**：`case_nrf2_keap1` 用「区室节点 + `transports` 边」表达入核，没有容器
   嵌套、没有膜图元；`SKILL.md`「Hard constraints」已写明。
5. **布局是固定网格/spring**：DAG 的层间距由画布宽度决定，节点多时会拥挤；有环图用
   spring(seed=42)，实体顺序会影响布局。`tests` 用「边穿过无关节点=0」作为可读性代理指标，
   但它不等于人工审美判断。
6. **机制因果是人工判断**：来源只锚定到数据库条目/材料句子，边的方向由作者按通路注释整理，
   没有第二人独立复核。
7. **没有 GitHub 链接**：按诚实要求不填 `GITHUB_URL.txt`，该项 5 分放弃。
8. **`output_contract` 仅透传**：`assemble_result.py` 支持 `spec.output_contract` 或
   `--contract case.json`，但字段名未公开，未对官方 schema 做验证。

## 8. 复跑

```bash
cd Bohrium_Final_Submission/Challenge_03
python tests/run_tests.py            # 17/17，写 tests/test_v3_output.txt
python ../Final_Benchmark/stress_harness.py --scripts skill/scripts --kind figure \
       --out tests --label ch03 --shared ../Shared_Skills   # 10/10
```

单案例：

```bash
python skill/render_mechanism.py works/case_tgfb_smad/spec.json /tmp/out
python skill/scripts/validate_outputs.py works/case_tgfb_smad/spec.json /tmp/out \
       --kind figure --preflight /tmp/out/preflight.json
python skill/scripts/assemble_result.py works/case_tgfb_smad/spec.json /tmp/out
```

## 9. 版本

V3，2026-12-09。共享脚本快照 2026-12-09 15:19（UTC+8）；`Shared_Skills` 在快照后未再变化
（stress drift = identical）。V2→V3 变更见 `changelog_v2_v3.md`。
