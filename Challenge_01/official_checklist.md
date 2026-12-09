# 官方要求逐项核对（challenge-98e5a474）

核对对象：`official_tasks/CH01_challenge-98e5a474/task.md`（下称 task.md，行号按该文件）
与 `challenge.json` 的 `resources`、`scoring`。
状态口径：**通过** = 本地有可复现证据；**不通过** = 明确缺失或与要求冲突；
**未验证** = 本地无法验证（Harbor、隐藏案例、平台工具、官方契约）。

## A. 题目与提交材料（task.md §1、§3）

| # | task.md 条款 | 要求 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| A1 | L5「围绕…制作一个可被 Agent 调用的 Skill，在组织方提供的 3 个固定科研案例上完成实际任务」 | 提交可加载的 Skill，而不是一次性脚本 | 通过（本地） | `skill/SKILL.md` + `skill/scripts/` 10 个脚本；`works/` 用同一套脚本跑通 3 正向 + 1 负向 |
| A2 | L8「你不需要自带正式测试案例，也不需要提交预先写好的答案」 | 不把正式答案塞进 Skill | 通过 | `skill/` 内无 `figure.*`、无 `result.json`、无 `works/` 图稿；`examples` 仅为 SKILL.md 内联的 synthetic 片段 |
| A3 | L54–55「Skill 本体：SKILL.md，以及实际使用的提示、规则或处理流程；写清用途、适用条件、调用方式、输入输出和异常处理」 | SKILL.md 覆盖五要素 | 通过 | `skill/SKILL.md`：frontmatter name/description；正文"适用/不适用"、`## Workflow` 8 步含命令行、`## Failure modes` 14 行、`## Validation`、`## Hard constraints` |
| A4 | L58「运行必需的脚本与资源：写清版本、安装方式、路径、来源和使用条件」 | 依赖可追溯 | 通过（本地） | `skill/references/environment.md`：Python 3.11.9 / matplotlib 3.8.2 / networkx 3.4.2 / PyMuPDF 1.28.5、pip 安装命令、CJK 字体安装、路径表、脚本清单与平台风险；`interface.md` 写 CLI 与退出码 |
| A5 | L60「使用与方法说明：完整调用步骤、输入输出解释、关键方法、适用场景、限制、失败处理和自查方法」 | 可被他人独立使用 | 通过（本地） | `SKILL.md` Workflow/Validation/Failure modes；`references/interface.md` 字段与退出码；`works/README.md` 复现步骤 |
| A6 | L61「最小调用示例：至少一组输入、调用方式和示意输出；示意输出须标明为示例」 | 示例 + 明确 synthetic | 通过 | `SKILL.md` 末节「最小调用示例」逐字标注 **示例（synthetic，非正式案例结果）**，含 spec、material、5 条命令、节选 result.json |
| A7 | L65「每个案例返回一份结构化结果，保留输入标识、主结果、证据/来源定位、运行状态和不确定性」 | result.json 字段 | 通过（本地） | 每案例 `result.json` 含 `case_id`、`status`、`all_pass`、`files`、`counts`、`verification`、`source_anchoring`；partial 时含 `limits`；`provenance.json` 给出每个实体/关系的 source |
| A8 | L69「可编辑源文件：分层源文件；实体、关系、图例和数据映射正确」 | 可编辑 SVG | 通过（机械） | `figure.svg` 用 `svg.fonttype=none`；preflight 统计 `<text>` 数 ≥ 实体+标题+关系类型（autophagy 13≥13）；每个实体/关系在 `provenance.json` 有 source |
| A9 | L70「导出件：目标格式、尺寸、分辨率、字体和色彩检查」 | PNG/PDF 可打开、DPI 达标 | 通过（机械） | PNG 300 DPI、IEND 完整；PDF `%%EOF` 完整；尺寸来自 `export.width_in/height_in`；字体检查仅到"无缺字警告"（见 D3） |
| A10 | L71「来源与修改记录：元素来源、版本、数据映射和人工确认」 | 来源 + 版本 + 修改 | 通过（本地） | `provenance.json.spec_sha256`；`source_check.json` 逐元素问题列表；`edit_demo/change_record.json` 记录前后 sha 与增删关系 |
| A11 | L73「材料缺失、无法判断和运行失败要分别说明」 | 三类状态分开 | 通过 | `Failure modes` 表分别覆盖缺失 source、`source not found`、render/validate 失败；`result.json.limits` 记录 partial 原因 |

## B. Harbor 技术提交约定（task.md L79–91）

| # | 条款 | 要求 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| B1 | L82「Create /app/submission/SKILL.md」 | Skill 根有 SKILL.md | 通过 | `skill/SKILL.md`（上传包根） |
| B2 | L82「Use valid name/description YAML frontmatter」 | name 小写连字符 + description | 通过 | `name: scientific-schematic-renderer`；description 为中文单段，含用途与边界 |
| B3 | L82「Do not submit prepared answers or formal test outputs」 | 无预制正式答案 | 通过 | `skill/` 15 个文件全为文档/脚本/占位 URL；无图稿、无 result.json、无正式案例输出 |
| B4 | L82「evaluator installs the actual Skill under /skills/weekly-skill」 | 路径可适应该安装点 | 通过（文档） | `SKILL.md` 全部命令使用 `/skills/weekly-skill/scripts/...`；`references/interface.md` 说明可用 `SKILL_DIR` 替换 |
| B5 | L84「At execution time original input is /input/case.json and task.md」 | 读真实输入 | 通过（本地模拟） | works 每个案例有 `input/case.json` + `material.txt`；`run_works.py` 从 spec 读取 `case_id`/`output_contract`；`references/interface.md` 明确不按标签猜内容 |
| B6 | L84「PDF parsing receives the actual PDF without a pre-extracted answer layer」 | 能解析真实 PDF | 未验证 | `skill/scripts/extract_pdf.py` 用 PyMuPDF；本地对生成的 `figure.pdf` 冒烟测试可提取拉丁标签，但**未用真实论文 PDF（含中文）验证**；SKILL 优先建议 `pdf-text-tool` |
| B7 | L84「Work under /app/work; final actual results and editable artifacts belong under /app/output」 | 中间件/交付分离 | 通过（文档+本地） | Workflow 第 1/3/4 步写 `/app/work`，第 5–7 步写 `/app/output`；本地 `works/<case>/input` 与 `output/` 分离 |
| B8 | L84「result.json with all original output_contract fields and case_id」 | 透传契约 + case_id | 未验证（官方字段未知） | `assemble_result.py` 原样透传 `spec.output_contract`；`case_id` 存在。**官方 output_contract 字段未公开**，无法确认"all fields" |
| B9 | L84「Include honest status, sources, uncertainty and change records」 | 诚实状态/来源/不确定性/修改 | 通过 | `status` 由 preflight+source_check 决定；`limits`；`source_anchoring.problems`；`edit_demo/change_record.json`；本报告 §7 列未验证项 |
| B10 | L84「Editable Office/slide/diagram outputs should also have real rendered PDF/PNG previews for inspection」 | 真实预览 | 通过（本地） | `figure.png`/`figure.pdf` 是渲染器真实产物，可人工检查；**平台渲染器预览未生成**（本地无 `pdf-render-tool`/`office-renderer`），`renderer_available=false` |
| B11 | L84「A partial result must identify its limits」 | partial 必带 limits | 通过 | `case_negative_unsourced/output/result.json` 的 `limits` 明确 `all_pass=False, all_anchored=False` |
| B12 | L84「Do not fabricate missing software state or scientific data」 | 不虚构 | 通过 | `tool_adapters.md` 写明本地三工具缺失；所有材料标注"自编教学样例"；未声称 Harbor 通过 |
| B13 | L86「64 model requests, 900 seconds, 16384 tokens per response」 | 预算写入 Skill | 通过（声明） | `SKILL.md` `## Budget` 原文写入；本地运行不消耗模型请求，未做 64 次上限实测 |
| B14 | L86「at most 50 UTF-8 text files, 500KB each and 2MB total, no symlinks」 | 包体约束 | 通过 | 实测 15 文件、合计 88,738 B、最大 16,168 B、15/15 UTF-8、0 symlink（详见 `final_report.md` §6.2） |
| B15 | L86「Runtime artifacts may be binary and are retained independently of final JSON validity」 | 二进制产物独立保留 | 通过 | `figure.svg/png/pdf` 与 JSON 同目录保留；`works/` 不依赖 JSON 通过才保留图像 |
| B16 | L88「实际输入文件和原论文是事实依据；不依据错误的领域标签补造数据」 | 以真实材料为准 | 通过（原则+本地） | `SKILL.md` Hard constraints 第一条；`verify_sources.py` 拒绝 source 不在材料中的条目；works 材料均标注来源性质 |
| B17 | L91「Provided resources and preinstalled tools are listed in environment/resources.yaml」 | 运行期读取资源清单 | 通过（文档） | `SKILL.md` Workflow 第 2 步与 `tool_adapters.md` 要求先读 `environment/resources.yaml`；本地无该文件，未实测解析 |
| B18 | L86「Three cases, three repetitions per condition」 | 平台三次重复 | 未验证 | 平台职责；本地只做 3 案例顺序执行 + 同进程 3 次 render（`multi_task_sequential`） |

## C. 组织方具体输入修订（task.md L94–95）

| # | 条款 | 要求 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| C1 | L95「Concrete source-bound drawing workorder: editable_relationship_schematic」 | 交付可编辑关系示意图 | 通过 | `case.json.task = editable_relationship_schematic`；`spec.relationships[]` 有向；输出 SVG 可编辑 |
| C2 | L95「Primary biological sources for figure03」 | 生物来源优先 | 未验证（不适用） | 本地 3 个正向案例均为生物通路（自噬/昼夜节律/UPR），但**不是 figure03 原文**；无法核对隐藏案例的 figure03 |
| C3 | L95「actual source data for charts」 | 图表用真实数据 | 不适用 | 本题选定方向为关系示意图，不含统计图表；未实现 chart 数据映射（`render_chart.py` 虽在包内，但本 Skill 的 Workflow 不走该路径） |
| C4 | L95「Real editable SVG/PNG/PDF and source-preserving edit required」 | 三种格式 + 源码保持编辑 | 通过（本地） | 每正向案例 SVG/PNG/PDF 齐全；`edit_demo` 前后两版均由同一 `render_schematic.py` 重绘，`change_record.json` 记录 spec 变化 |
| C5 | L95「scientific judgement remains native/LLM Judge, not a literal quote or export pass」 | 机械检查 ≠ 科学正确 | 通过（声明） | `SKILL.md` Validation 明确"人工/科学复核"；`verify_sources` 的 `note` 写"mechanical anchoring check only; not scientific certification"；本报告不把 export pass 当科学正确 |

## D. 评分维度相关（task.md L36–48）

| # | 维度 | 本地能证明的证据 | 缺什么 |
| --- | --- | --- | --- |
| D1 | 实际效果 40（完成度/正确性/完整性/可核验性） | 3 正向 complete + 1 负向 partial；SVG/PNG/PDF 真实；source 逐条锚定；`provenance.spec_sha256` | 隐藏案例金标准、与基础 Agent 的对照、专家对科学正确性的判断 |
| D2 | 使用增益 25（质量/效率/可验证） | 一条命令跑完 4 步；`run_tests.py` 77 断言；重复运行确定性 | 未做 A/B 计时与人工修改量统计；无白板 |
| D3 | 创新增益 15（新增能力/方法/证据） | 实体—关系抽取 + 来源锚定 + 导出结构检查 + 源码保持编辑 | 与现成工具（Graphviz/draw.io）的对照实验；创新点边界未量化 |
| D4 | 可靠体验 10（调用/稳定/异常） | 非法 JSON→2、缺字段→2、缺来源→1、截断产物→1、多任务不污染 | Harbor 实跑；不同字体环境；平台工具缺失场景只做了文档处置 |
| D5 | 生态贡献 10（文档/复用/分享） | SKILL.md + interface.md + tool_adapters.md + works/README；10 个共享脚本可复用 | GitHub 公开链接未提供；无示例图库/模板集；无外部用户反馈 |

## E. GitHub 附加分（task.md L48、L75–77）

| # | 条款 | 状态 | 说明 |
| --- | --- | --- | --- |
| E1 | L48「提交本题作品的 GitHub 公开链接…评审无需登录即可打开」 | **不通过（待用户提供）** | 未编造 URL |
| E2 | L75–77「提交目录根路径放置 GITHUB_URL.txt，第一行写链接」 | **不通过（占位）** | `Challenge_01/GITHUB_URL.txt` 与 `skill/GITHUB_URL.txt` 第一行均为 `TBD — 请用户提供…`，在用户替换前不是有效链接 |

## F. 明确未验证清单

1. Harbor Linux 容器实跑（`/input`、`/app/work`、`/app/output`、CJK 字体、PyMuPDF）。
2. 官方 3 个隐藏案例的内容与金标准。
3. 官方 `output_contract` 的真实字段。
4. `font-discovery` / `pdf-render-tool` / `office-renderer` 的实际调用。
5. 真实论文 PDF（尤其中文）的抽取质量。
6. GitHub 公开链接与匿名可访问性。
7. 64 请求 / 900 秒预算在真实模型调用下的占用。
