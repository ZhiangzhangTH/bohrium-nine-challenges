# 质量评估（quality_assessment.md）

**口径**：本文件不自评分数、不写“优秀/领先”等结论，只列**可核验证据**与**缺证据**。
证据均指向实际文件或测试 ID（`tests/run_tests.py` T01–T17、`tests/stress_output.txt`）。
评估对象：`Challenge_03/skill/`、`works/`、`tests/`（V3，2026-12-09）。

---

## 1. 实际效果（对应 40 分：完成度 15 / 正确性 15 / 完整性 5 / 可核验性 5）

### 有证据

| 证据 | 位置 | 实测 |
|---|---|---|
| 3 个新案例完整走完四步 | `works/case_*/` | `result.json.status=complete`，`all_pass=true`，`all_anchored=true` |
| 机械检查逐项通过 | `works/*/preflight.json` | 每案例 10/10：4 个文件存在、SVG `<text>` 数（12/10/13）、PNG 300 DPI、PNG IEND、PDF %%EOF、provenance 覆盖（7/6、5/5、7/6）、无 UNSPECIFIED |
| 来源逐元素锚定 | `works/*/source_check.json` | 13/13、10/10、13/13 元素锚定；0 problems |
| 关系语义可区分 | T13 | 5 种 type 的（颜色, 线型, 端点）指纹互异；5 种颜色均出现在 NRF2 的 SVG；`legend` 键集合 = 图面 type 集合 |
| 方向/类型未混用（机械层） | `spec.json` + `figure.svg` | `inhibits` 全部为 `#c62828` + bar；`activates` 为 `#2e7d32` + arrow；`transports` 为 `#00695c` + 点线 |
| 负反馈环被识别并单独布局 | T03/T06 | `has_cycle=true`；min_pairwise_distance 2.72 / 3.69；无节点重叠 |
| 边不穿过无关节点 | T05–T07 `layout_metrics` | 三案例均为 0 条 |
| 失败案例可复核 | `works/case_reject_missing_entity/` | rc=2、无图、preflight 0/10、`status=partial`、`limits` 写明原因 |
| 改一个标签可重导 | T17 | 新文本进入 SVG、旧文本消失、PNG/PDF 重生成、`spec_sha256` 变化 |
| V2 四个旧案例无回归 | T01–T04 | 4/4 complete；旧几何/语义仍通过 |

### 缺证据 / 弱证据

- **官方 3 个隐藏案例未运行**：无法证明在官方输入上的完成度与正确性；本地 3 个案例是自建夹具。
- **科学正确性没有独立复核**：边的方向、SKI/SOCS1 的抑制关系、NRF2 的入核步骤均由作者按
  通路注释整理，只有单一来源锚定，没有第二人/第二种数据库交叉验证。
- **没有数值编码**：本批材料没有表达量/显著性/时间点，故“颜色/线宽/大小编码数据”这一项
  没有可展示的实现；`legend` 只覆盖关系类型，不覆盖实体类别。
- **区室不是真正的空间布局**：`case_nrf2_keap1` 的“细胞核”是独立节点，不是容器；读者无法从
  图上判断膜内外拓扑，只能靠 `transports` 边。
- **“正确性”只能到机械层**：脚本能证明“抑制是红短杠、激活是绿箭头”，不能证明“这条边在生物学上
  应该存在”。

---

## 2. 使用增益（对应 25 分：质量 15 / 效率 5 / 可验证 5）

### 有证据

| 证据 | 位置 | 实测 |
|---|---|---|
| 固定四步、命令可复制 | `SKILL.md` 的 Workflow | 每案例 4 条命令，退出码可判定 |
| 单案例端到端耗时 | T05–T07 | 2.53 s / 2.97 s / 2.50 s（含 4 个子进程与 300 DPI 导出） |
| 全套回归耗时 | `test_v3_output.txt` | 17 项 32.2 s（07:31:40→07:32:12 UTC） |
| 结果自动组装，避免手填漏字段 | `assemble_result.py` | `status` 由 preflight/anchoring 决定；`files` 按真实存在文件生成 |
| 失败前置，减少无效重画 | `verify_sources.py` | 来源未锚定 → rc=1，不进入渲染（T14） |
| 结构错误前置 | `render_schematic/mechanism` | 缺实体/引用缺失 → rc=2（T09/T10） |
| 布局质量可度量 | `layout_metrics()` | 穿节点数、最小成对距离、span 可复算 |

### 缺证据

- **没有同输入的基础 Agent 对照**：无法证明“加载 Skill 后比不加载质量更高/更省时”。
- **没有人工改图条目/轮次/工时的计数**：效率增益只有机器耗时，没有人因数据。
- **没有重复运行的用户可用性测试**：只有同一作者按说明复跑。
- **不能证明“减少重导出次数”**：只证明了导出失败会被校验拦截。

---

## 3. 创新增益（对应 15 分：新能力 5 / 方法 5 / 证据 5）

### 有证据

| 证据 | 位置 | 说明 |
|---|---|---|
| 文字→图元/边的结构化映射 | `SKILL.md`「实体抽取与命名规则」/「关系抽取与类型映射」+ `references/relationship_grammar.md` | 6 类实体、6 类关系、判定顺序（先方向后类型再证据） |
| 箭头类型的语义判定 | `fig_common.REL_STYLE` + T13 | 5 种 type 的颜色/线型/端点三元组互异，且真实写入 SVG |
| 图例与图面一致性校验 | `semantic_checks()` + preflight | legend 键集合 = 实际 type 集合；SVG `<text>` 数下界 |
| 来源锚定门（渲染前） | `verify_sources.py` + T14 | 去空白子串匹配；未锚定不渲染 |
| 布局缺陷的可复算修正 | `render_mechanism.py` | ① 有环 spring 的节点感知边距；② 边裁剪到节点框边界（否则箭头/bar 被框盖住） |
| 可读性代理指标 | `layout_metrics()` | 边穿过无关节点的条数，三案例均为 0 |
| 改标签重导的可验证闭环 | T17 | 文本、PNG/PDF、spec 哈希三处同时变化 |

### 缺证据

- **没有与现有方案对照**：未与 BioRender、PathVisio、Cytoscape、draw.io 模板等做同任务比较，
  不能证明“基础 Agent 或现有绘图方案不具备”。
- **没有外部评审/发表**：创新点只在本仓库内自证。
- **方法不是全新算法**：布局仍是 networkx spring + 固定网格，创新主要在“规则化 + 机械校验 +
  渲染缺陷修正”的工程组合，不宜夸大。
- **修正属于补丁而非上游修复**：共享 `fig_common.py` 仍未合并这两处修正，其他挑战若直接用
  `render_schematic.py` 仍会遇到裁切/箭头被盖。

---

## 4. 可靠体验（对应 10 分：调用 3 / 稳定 4 / 异常 3）

### 有证据

| 证据 | 位置 | 实测 |
|---|---|---|
| 一键回归 | `tests/run_tests.py` | 17/17 PASS |
| 跨题压力 | `tests/stress_output.txt` | 10/10 PASS（basic×3、incomplete、malformed、missing file、corrupted、multi、drift、sharedmod） |
| 非法 JSON | T08 | 3 个入口均 rc=2，stderr 一行，无 Traceback |
| 缺 entities | T09 | rc=2，`spec.entities is empty` |
| 引用缺失实体 | T10 | rc=2，`unknown entity id`，无部分图残留 |
| 截断产物 | T11 | SVG 截断 → `<text>` 检查失败；PDF 截断 → `%%EOF` 失败；均 rc=1 |
| 多任务连续 | T12 | 同进程 3 次渲染，provenance.case_id 各自正确 |
| 可复现 | T16 | 归一化时间戳/随机 id 后 SVG 完全一致 |
| 共享模块一致性 | stress `drift` | 10 个脚本与 `Shared_Skills` identical |
| 共享常量可穿透 | stress `sharedmod` | 改 `#2e7d32`→`#FF00FF` 后新颜色出现在 SVG |

### 缺证据 / 已知弱点

- **未在官方环境（Harbor `/app`）实跑**：路径、权限、字体、`/input/case.json` 的实际 schema 未验证。
- **大图可读性未达标**：40 节点长图能 rc=0 跑通，但固定网格下节点必然拥挤；没有自动分页/子图。
- **有环图对实体顺序敏感**：spring 初值依赖节点顺序，换顺序会换布局；目前靠人工用
  `layout_metrics()` 选顺序，不是自动最优。
- **中文依赖系统字体**：无 CJK 字体的环境会退化方框；`font-discovery` 本地缺失，未做跨环境字体矩阵测试。
- **异常覆盖有限**：未测磁盘满、权限拒绝、并发写同一 outdir、超长标签（>40 字符）等。

---

## 5. 生态贡献（对应 10 分：文档 3 / 复用 4 / 分享 3）

### 有证据

| 证据 | 位置 | 说明 |
|---|---|---|
| 文档完整 | `SKILL.md`（14 个小节）、`works/README.md`、`works/SOURCE_VERIFICATION.md`、`references/relationship_grammar.md`、`references/package_manifest.md` | 用途、适用条件、输入输出、四步命令、异常、限制、依赖、版本、来源 |
| 资源可复用 | `skill/scripts/`（10 个共享脚本）、`render_mechanism.py`、`tests/cases/`（5 个夹具）、`tests/legacy_v2/`（4 个） | 换材料即可复用；夹具可作为新题集 |
| 可离线复跑 | `tests/run_tests.py` | 只依赖 matplotlib/networkx；无网络、无私有文件 |
| 版本可追溯 | `package_manifest.md`（sha256）、`provenance.spec_sha256`、`run.log` | 脚本与输入都可定位到字节 |
| 案例可分享 | `works/` 3 正 + 1 负 | 含图、来源、检查、状态，可直接作为教学/评审样例 |

### 缺证据

- **没有 GitHub 公开链接**：`GITHUB_URL.txt` 未创建，分享推广值为 0（放弃 5 分加分）。
- **没有外部使用者/引用**：无 issue、无 fork、无第三方复跑记录。
- **没有 LICENSE**：他人复用时的授权不明确。
- **文档语言单一**：仅中文；英文使用者需自行翻译。
- **案例规模小**：4 个案例、18 个实体总量，未覆盖发育、免疫、代谢等更复杂通路。

---

## 6. 汇总（证据强度，不是分数）

| 维度 | 强证据 | 弱证据 | 缺证据 |
|---|---|---|---|
| 实际效果 | 四步全绿、10/10 preflight、来源 13/13、负例可复核、改标签重导 | 语义只到机械层；区室是扁平图；无数值编码 | 官方案例、独立科学复核 |
| 使用增益 | 固定命令、2.5–3.5 s/案例、自动组装、前置失败 | 只有机器耗时 | 基线对照、人工改图计数 |
| 创新增益 | 规则化映射、图例/类型校验、来源门、两处渲染修正、穿节点度量 | 工程组合而非新算法；补丁未上游化 | 与现有工具对照、外部评审 |
| 可靠体验 | 17/17 + 10/10、错误码清晰、确定性、drift/sharedmod | 大图拥挤、顺序敏感、字体依赖 | 官方环境实跑、极端异常 |
| 生态贡献 | 文档/夹具/脚本/清单齐全、可离线复跑 | 规模小、单语 | GitHub、外部用户、LICENSE |
