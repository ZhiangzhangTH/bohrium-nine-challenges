# 官方题面逐项核对（official_checklist.md）

依据：`bohrium/official_tasks/CH03_challenge-83d4f050/task.md`（97 行，下文以 `Lx` 标注行号）。
状态用语：**满足** / **部分满足** / **未验证** / **未提交** / **不适用**。
每条只引原文 + 给证据路径，不复述口号。

## A. 题目介绍与任务闭环（L1–L34）

| # | task.md 原文（行号） | 状态 | 证据 |
|---|---|---|---|
| A1 | “你需要围绕‘生物机制图与通路图’制作一个可被 Agent 调用的 Skill”（L3） | 满足 | `skill/SKILL.md` 有合法 YAML frontmatter（`name: bio-mechanism-pathway-figure`，description 359 字符，PyYAML 解析通过）；四步命令可直接执行 |
| A2 | “在组织方提供的 3 个固定科研案例上完成实际任务”（L3） | 未验证 | 官方 3 个隐藏案例未提供，本地未运行；仅用 V3 新夹具 + V2 夹具验证能力 |
| A3 | “从材料中提取实体、关系、数据和图面约束”（L9） | 满足 | `SKILL.md`「实体抽取与命名规则」/「关系抽取与类型映射」/「spec.json 结构」+ `references/relationship_grammar.md`；4 个案例的 `spec.json` 均由材料逐条抽取并锚定 |
| A4 | “完成指定示意图、机制图、流程图或图表编辑”（L10） | 满足 | `works/*/figure.svg|png|pdf`；3 正例均 complete |
| A5 | “同时交付可编辑源文件和目标导出件”（L11） | 满足 | SVG 文本为 `<text>`（preflight 的 “SVG has editable `<text>` for every label” 通过）；PNG 300 DPI；PDF 矢量 |
| A6 | “标注每个关键元素的来源、版本和导出检查结果”（L12） | 满足 | `provenance.json`（逐元素 source + spec_sha256）、`source_check.json`、`preflight.json`（required/measured）、`result.json` |
| A7 | “生物实体（基因、蛋白、复合物、细胞类型、亚细胞区室）…相互作用（激活、抑制、结合、修饰、转运）…通路方向…颜色、线宽、大小编码”（L15） | 部分满足 | 实体 6 类（gene/protein/complex/cell/compartment/component）与 6 类关系均有视觉语法；**未做数值编码**（本批材料无数值），图例只覆盖关系类型，不含类别图例 |
| A8 | “判断…三件事：能否回溯…图例、颜色映射与图形本身是否自洽…其他人能否打开源文件改掉一个标签并重新导出”（L21） | 满足 | T14（来源锚定拦截）、T13（5 种 type 颜色/线型/端点互异且 legend=types）、T17（改标签重导，旧文本消失、新文本出现、PNG/PDF 重生成） |
| A9 | 五个突破方向（L27–L31） | 部分满足 | 方向 1（命名规则）、2（关系语法）、3（分层/spring 布局）、5（可编辑导出）有实现；方向 4（数据编码）未做；方向 3 的区室仅为扁平图 + 转运边 |
| A10 | “平台固定运行 3 个案例，比较不加载 Skill 与加载参赛 Skill”（L34） | 未验证 | 对照由平台生成；本地无基础 Agent 基线，不能量化增益 |

## B. 评分维度（L40–L46）——只列可核验材料，不自评分数

| 维度（原文行号） | 可得证据 | 缺证据 |
|---|---|---|
| 实际效果 40（L42：任务完成度/正确性/完整性/可核验性） | 3 正例四步全绿、10/10 preflight；负例被拒；每案例 10 个文件可复核 | 官方案例未跑；科学因果未经第二人复核 |
| 使用增益 25（L43：质量/效率/可验证） | 4 条命令 + 1 个测试入口；单案例管线 2.5–3.5 s；`result.json` 自动组装 | 无同输入基础 Agent 对照；无“减少改图条目/轮次”的实测计数 |
| 创新增益 15（L44：新能力/方法/证据） | 文字→spec 规则、来源锚定门、legend/type 一致性、边框裁剪与有环边距修正、穿节点度量 | 未与 BioRender/PathVisio/Cytoscape 等现有方案做对照；无外部评审 |
| 可靠体验 10（L45：调用/稳定/异常） | 17/17 回归、10/10 压力；非法 JSON rc=2 无 traceback；截断产物 rc=1；多任务连续无状态泄漏 | 未在官方输入上运行；>15 节点可读性未达标（仅能跑通） |
| 生态贡献 10（L46：文档/复用/分享） | SKILL.md + 关系语法 + 包清单 + 4 案例 + 测试夹具，均可离线复跑 | 无 GitHub 链接；无外部使用者；无 LICENSE |

## C. 提交材料（L56–L63）

| # | task.md 原文（行号） | 状态 | 证据 |
|---|---|---|---|
| C1 | “`SKILL.md`，以及实际使用的提示、规则或处理流程；写清用途、适用条件、调用方式、输入输出和异常处理”（L60） | 满足 | `SKILL.md` 的「适用条件」「输入与输出」「Workflow」「Validation」「Failure modes」「Hard constraints」「运行环境与依赖」 |
| C2 | “平台能据此加载并执行给定案例，不能用预制答案代替实际运行”（L60） | 部分满足 | 本地按 SKILL 命令从材料重新生成 4 个案例；但未在 Harbor 平台加载运行 |
| C3 | “实际依赖的脚本、配置、模板、词表或其他资源；写清版本、安装方式、路径、来源和使用条件”（L61） | 满足 | `skill/scripts/` 10 个共享脚本（版本/sha256/来源见 `references/package_manifest.md`）；`render_mechanism.py` 说明；依赖 `pip install matplotlib networkx` |
| C4 | “文件齐备、路径有效，不依赖作者未说明的个人文件或手工操作”（L61） | 满足 | 所有脚本自包含；`tests/run_tests.py` 一键复跑；无绝对路径依赖 |
| C5 | “完整调用步骤、输入输出解释、关键方法、适用场景、限制、失败处理和自查方法”（L62） | 满足 | `SKILL.md` 的「Workflow」「Validation」「Failure modes」「Hard constraints」+ `works/README.md` 限制 + `tests/run_tests.py` 自查 |
| C6 | “至少一组输入、调用方式和示意输出；示意输出须标明为示例”（L63） | 满足 | `SKILL.md`「最小调用示例（示例（synthetic））」+ `references/example_synthetic_spec.json`/`_material.txt`；实测 `status=complete`、preflight 10/10 |

## D. 运行后的输出要求（L66–L73）

| # | task.md 原文（行号） | 状态 | 证据 |
|---|---|---|---|
| D1 | “可编辑源文件…实体、关系、图例和数据映射正确”（L67） | 满足 | `figure.svg`（`svg.fonttype=none`，文字 `<text>`）；preflight 校验 `<text>` 数 ≥ 实体+标题+图例 |
| D2 | “导出件…目标格式、尺寸、分辨率、字体和色彩检查”（L68） | 满足 | PNG 300 DPI（pHYs 实测 300）+ IEND 完整；PDF `%PDF`+`%%EOF`；SVG 保留字体族名 |
| D3 | “来源与修改记录…元素来源、版本、数据映射和人工确认”（L69） | 满足 | `provenance.json`（来源+spec_sha256+layout）、`source_check.json`、`run.log`、`works/SOURCE_VERIFICATION.md` |
| D4 | “材料缺失、无法判断和运行失败要分别说明”（L71） | 满足 | 负例 `case_reject_missing_entity` 保留 `preflight=false`、`result=partial`、`limits`；`SKILL.md`「Failure modes」列出各失败模式与处置 |
| D5 | “每个案例返回一份结构化结果，保留输入标识、主结果、证据/来源定位、运行状态和不确定性”（L66） | 满足 | `result.json` 含 `case_id`、`status`、`files`、`verification`、`source_anchoring`、`layout`、`limits` |

## E. GitHub 公开链接（L50、L75–L79）

| # | 原文 | 状态 | 说明 |
|---|---|---|---|
| E1 | “提交本题作品的 GitHub 公开链接…得 5 分”（L50） | 未提交 | 无公开仓库，未创建 `GITHUB_URL.txt`；不编造链接，放弃该项 5 分 |
| E2 | “请在提交目录根路径放置 `GITHUB_URL.txt`，第一行写 GitHub 链接”（L79） | 未提交 | 同上；提交前需由有仓库权限的人补填 |

## F. Harbor 技术提交约定（L83–L88）

| # | 原文（行号） | 状态 | 证据/说明 |
|---|---|---|---|
| F1 | “Create /app/submission/SKILL.md … valid name/description YAML frontmatter”（L84） | 满足 | 本地 `skill/SKILL.md` 可直接映射为 `/app/submission/SKILL.md`；frontmatter 解析通过 |
| F2 | “Do not submit prepared answers or formal test outputs”（L84） | 满足 | `skill/` 无任何图稿产物；示例仅 3 个合成实体，且明确标注「示例（synthetic）」 |
| F3 | “original input is /input/case.json and task.md … Read actual files”（L86） | 部分满足 | Workflow 第 1 步要求读实际材料；`case.json` 的 `output_contract` 仅透传，字段名未公开 |
| F4 | “final actual results and editable artifacts belong under /app/output, including result.json with all original output_contract fields and case_id”（L86） | 部分满足 | `result.json` 有 `case_id` 与 `output_contract` 透传机制（`assemble_result.py --contract`）；未对官方字段名验证 |
| F5 | “Include honest status, sources, uncertainty and change records”（L86） | 满足 | `status` 由 preflight/anchoring 决定；`source_check`/`provenance`；`limits`；`changelog_v2_v3.md` |
| F6 | “Editable … outputs should also have real rendered PDF/PNG previews”（L86） | 满足 | 每正例都有真实 `figure.png` + `figure.pdf`（非占位） |
| F7 | “A partial result must identify its limits”（L86） | 满足 | 负例 `result.json.limits` 明确写 partial 原因 |
| F8 | “Do not fabricate missing software state or scientific data”（L86） | 满足 | `SKILL.md`「运行环境与依赖」明写 `font-discovery`/`office-renderer` 本地缺失；无编造数值/DOI；`works/SOURCE_VERIFICATION.md` 列“未核对”的内容 |
| F9 | “Execution budget: 64 model requests, 900 seconds, 16384 tokens per response”（L88） | 不适用 | Skill 本身不发起模型调用；本地单案例管线 2.5–3.5 s（含 4 个子进程），远低于 900 s |
| F10 | “Skill resources: at most 50 UTF-8 text files, 500KB each and 2MB total, no symlinks”（L88） | 满足 | 16 文件 / 最大 20,202 B / 合计 93,137 B / 无 symlink / 全 UTF-8（T15 实测） |

## G. 组织方具体输入修订（L96–L97）

| # | 原文 | 状态 | 证据 |
|---|---|---|---|
| G1 | “Concrete source-bound drawing workorder: biological_mechanism_pathway”（L97） | 满足 | 四步管线以 `source_material.txt` 为唯一事实来源，`verify_sources` 渲染前门禁 |
| G2 | “Primary biological sources for figure03; actual source data for charts”（L97） | 部分满足 | 图稿来源为 KEGG/Reactome/UniProt/GO 条目（已核对 ID）；本题未做 charts，故无图表数据 |
| G3 | “Real editable SVG/PNG/PDF and source-preserving edit required”（L97） | 满足 | T17：改一个 label → 重导 → 新文本进入 SVG、旧文本消失、PNG/PDF 重生成、spec_sha256 变化 |
| G4 | “scientific judgement remains native/LLM Judge, not a literal quote or export pass”（L97） | 部分满足 | 机制方向与命名由人工/LLM 判断，脚本只做锚定与机械检查；本报告不把“导出通过”当作科学正确 |

## H. 结论

- 可机械核验的部分（文件、格式、来源锚定、错误处理、包体、复现、改标签重导）全部有实测证据。
- 不可机械核验的部分（官方隐藏案例、基线对照、科学因果、命名官方性、图形可读性）明确列为
  **未验证**，没有用文字自述替代运行证据。
- 未提交项：平台上传、GitHub 链接、`GITHUB_URL.txt`。
