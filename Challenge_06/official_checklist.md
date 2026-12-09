# 官方要求逐项核对（ppt-c7b80f0d / Challenge_06）

核对对象：`official_tasks/CH06_ppt-c7b80f0d/task.md`（下称 task.md，行号按该文件）
与同目录 `challenge.json` 的 `resources`、`scoring`。

状态口径：

- **通过（本地）**：本地有可复现证据；
- **部分**：有实现但存在明确缺口；
- **不通过**：本地明确缺失或与要求冲突；
- **未验证**：本地无法验证（Harbor、隐藏案例、平台工具、官方契约）。

## A. 题目定位与四步任务（task.md §1）

| # | task.md 条款 | 要求 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| A1 | L5「围绕…制作一个可被 Agent 调用的 Skill，在组织方提供的 3 个固定科研案例上完成实际任务」 | 提交可加载的 Skill，不是一次性脚本 | 通过（本地） | `skill/SKILL.md` + `skill/scripts/` 10 个脚本；`works/` 用同一套脚本跑通 3 正向 + 1 负向 |
| A2 | L8「你不需要自带正式测试案例，也不需要提交预先写好的答案」 | 不把正式答案塞进 Skill | 通过 | `skill/` 16 个文件全为文档/脚本/占位 URL；无 pptx、无 `result.json`、无 works 产物；示例仅为 SKILL.md 内联 synthetic |
| A3 | L10「提取研究问题、方法、结果和限制形成主线」 | 主线四要素 | 通过（规则） | SKILL.md §3 四问（问题/方法/结果/限制）+ `mainline.json`；works 三个主题的主线均按此写 |
| A4 | L11「设计页级主张、图表引用和讲解顺序」 | 一页一主张 + 页序 | 通过 | SKILL.md §3 页序规则；works 每页 `title` 为陈述句，`source` 带 Fig/Table；tests 断言标题进入 pptx |
| A5 | L12「按模板生成可编辑演示文件及必要讲稿/备注」 | 可编辑 + notes | 部分 | 生成可编辑 pptx（原生文本框 + `notes_slide`），tests 断言每页 `has_notes=true`；**模板母版未适配**（`build_pptx.py` 空白版式），见 E1 |
| A6 | L13「为每页内容保留论文或材料定位并检查导出渲染」 | 页级定位 + 渲染检查 | 部分 | 页级定位通过（`[Page N]` + Fig/Table，16/16 解析正确）；**导出渲染未做**（本地无渲染器），只有结构 preflight |
| A7 | L17「把论文摘要和正文段落按顺序贴进页面，主线丢失」等失败模式 | 避免段落搬运 | 通过 | Hard constraints「一页一个主张 / 不整段粘贴」；`build_pptx.py` 只消费 bullets，不读 PDF 段落 |
| A8 | L17「图表的编号与正文引用错位」 | 编号可核对 | 部分 | `source` 同时含页码与图/表号；`verify_sources` 能发现错误**页码**（tests `source_page_locator`），但**不校验图号语义** |
| A9 | L17「示意图被当成实验数据展示」 | 标示示意 | 通过（规则） | works 中 Fig. 1A/1B/4C/4D 等示意图在 bullet 明写「示意…不是实验数据」 |
| A10 | L17「长句塞进窄文本框后溢出」 | 版面检查 | 部分 | SKILL.md 限制 bullet ≤ 40 字、正文 ≥ 18 pt；**无自动溢出检测**（依赖渲染预览人工检查） |
| A11 | L17「模板的标题、页脚、配色被覆盖」 | 模板保真 | 不通过（本地） | 未套用模板，故不存在"覆盖"，但也未满足"按模板"；见 E1 |
| A12 | L17「讲解备注要么缺失，要么重复页面文字」 | notes 独立 | 通过（规则） | Hard constraints「备注不复述页面」；works 的 notes 写过渡/预判提问 |
| A13 | L17「导出 PDF 或换机后字体被替换」 | 字体/导出检查 | 未验证 | 无渲染、无字体探测；`render_note.json` 记录 `renderer_available=false` |
| A14 | L21「主线是否与论文贡献一致，而不是按段落顺序搬运」 | 主线一致性 | 通过（本地合成） | works 页序为问题→方法→证据→结论→限制，与论文结构不同；**未在官方论文验证** |
| A15 | L21「每一页能否回溯到论文中的图、表、章节或数据」 | 页级可回溯 | 通过 | 16/16 正向 source 解析到真实页；`source_check.json` 0 problems；`evidence.json` 逐页记录 |
| A16 | L21「成品能否在指定模板与软件版本中正常打开、播放、编辑」 | 打开/编辑 | 部分 | python-pptx 重新打开通过（5 项 preflight）；未在 PowerPoint/LibreOffice 实机播放，未验证模板 |

## B. 交付材料（task.md §3 L53–65）

| # | 条款 | 要求 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| B1 | L59「Skill 本体：SKILL.md，以及实际使用的提示、规则或处理流程；写清用途、适用条件、调用方式、输入输出和异常处理」 | 五要素齐全 | 通过 | `skill/SKILL.md`：frontmatter name/description；开头用途/适用/不适用；`## Workflow` 10 步含命令；`## Failure modes` 16 行；`## Validation`；`## Hard constraints`；`## Budget` |
| B2 | L61「运行必需的脚本与资源：写清版本、安装方式、路径、来源和使用条件」 | 依赖可追溯 | 通过（本地） | `references/environment.md`：Python 3.11.9 / PyMuPDF 2.0.0 / python-pptx 1.0.2 / matplotlib 3.8.2、pip 命令、路径表、风险；`interface.md` 写 CLI/退出码 |
| B3 | L63「使用与方法说明：完整调用步骤、输入输出解释、关键方法、适用场景、限制、失败处理和自查方法」 | 可独立使用 | 通过（本地） | SKILL.md Workflow/Validation/Failure modes；`works/README.md` 复现步骤；`references/interface.md` 字段表 |
| B4 | L65「最小调用示例：至少一组输入、调用方式和示意输出；示意输出须标明为示例」 | synthetic 示例 | 通过 | SKILL.md 末节「最小调用示例」逐字标注 **示例（synthetic，非正式案例结果）**，含 slidespec、material、5 条命令、节选 result.json |
| B5 | L84–90「在提交包根目录放置 SUBMISSION.md，写清好任务/好作品/好效果」 | 说明三块内容 | 通过 | `skill/SUBMISSION.md`：好任务（结构重写痛点）、好作品（9 步用法）、好效果（本地实测数字与未证明项）；无账号/API Key |

## C. 运行后的输出要求（task.md §3 L66–76）

| # | 条款 | 要求 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| C1 | L68「每个案例返回一份结构化结果，保留输入标识、主结果、证据/来源定位、运行状态和不确定性」 | 结构化 result | 通过（本地） | 每案例 `result.json` 含 `case_id`、`status`、`all_pass`、`all_anchored`、`files`、`counts`、`verification`、`source_anchoring`、`output_contract`；partial 含 `limits` |
| C2 | L70「可编辑演示文件：页级结构、主张、图表、讲稿/备注和模板结果」 | 可编辑 deck | 部分 | 每案例 `presentation.pptx`（原生文本框、notes、封面+内容页，40–46 KB）；**无模板结果** |
| C3 | L70「页级证据映射：每页内容对应论文图、表、章节或数据；引用准确，未改写事实」 | 页级证据 | 通过（机械） | `evidence.json` 逐页 `slide_index/title/source`；`source_check.json` 每页锚定；图号语义靠模型复核（见 A8） |
| C4 | L71「渲染与版本记录：源文件、导出件、字体/模板和修改记录」 | 源+导出+版本 | 部分 | 源 pptx 与结构 preflight、`render_note.json`；**无导出 PDF/PNG**、无字体/模板记录、无跨版本修改记录 |
| C5 | L76「材料缺失、无法判断和运行失败要分别说明」 | 三类分开 | 通过 | Failure modes 表分行覆盖空文本/加密 PDF、图号错位/UNSPECIFIED、build/validate 失败；`limits` 记录 partial |

## D. Harbor 运行契约（task.md L92–104）

| # | 条款（原文） | 状态 | 证据/缺口 |
| --- | --- | --- | --- |
| D1 | L94「Create /app/submission/SKILL.md」 | 通过 | 上传包根为 `skill/SKILL.md` |
| D2 | L94「Use valid name/description YAML frontmatter」 | 通过 | `name: paper-to-academic-ppt`；description 单段中文，含用途与边界 |
| D3 | L94「Do not submit prepared answers or formal test outputs」 | 通过 | `skill/` 内无 deck/result/论文；只有文档与脚本 |
| D4 | L94「evaluator installs the actual Skill under /skills/weekly-skill」 | 通过（文档） | SKILL.md 命令全部用 `/skills/weekly-skill/scripts/...`；`interface.md` 说明可用 `SKILL_DIR` 替换 |
| D5 | L95「At execution time original input is /input/case.json and task.md」 | 通过（本地模拟） | SKILL.md §1 读 `/input/case.json` + `task.md`；works 每案例 `input/case.json` |
| D6 | L95「PDF parsing receives the actual PDF without a pre-extracted answer layer」 | 部分 | `extract_pdf.py` 直接解析真实 PDF；**只用合成单栏 PDF 验证**，未用真实期刊 PDF |
| D7 | L95「Work under /app/work; final actual results and editable artifacts belong under /app/output」 | 通过（文档+本地） | Workflow 中间件写 `/app/work`，交付写 `/app/output`；works `input/` 与 `output/` 分离模拟 |
| D8 | L95「result.json with all original output_contract fields and case_id」 | 未验证（字段未知） | `assemble_result.py` 原样透传 `spec.output_contract`，`case_id` 存在；**官方字段未公开**，无法确认 "all fields" |
| D9 | L95「Include honest status, sources, uncertainty and change records」 | 通过 | `status` 由 preflight+source_check 决定；`limits`；`source_anchoring.problems`；`render_note.json`；本目录四份报告列未验证项 |
| D10 | L95「Editable Office/slide/diagram outputs should also have real rendered PDF/PNG previews for inspection」 | **不通过（本地）** | 本地无 `office-renderer`/soffice，**未生成任何真实预览**；`render_note.json` 全部 `renderer_available=false`。平台上应由 `office-renderer` 补齐（SKILL.md §8） |
| D11 | L95「A partial result must identify its limits」 | 通过 | `works/case_negative/output/result.json.limits` 明确 `all_pass=False, all_anchored=False`；`source_anchoring.problems` 列出两条原因 |
| D12 | L95「Do not fabricate missing software state or scientific data」 | 通过 | `works/env_probe.json` 记本地工具全缺；所有论文标注 synthetic；未声称 Harbor 通过；未编造分数 |
| D13 | L96「64 model requests, 900 seconds, 16384 tokens per response」 | 通过（声明） | `## Budget` 原文写入；本地脚本不消耗模型请求，未实测上限 |
| D14 | L96「at most 50 UTF-8 text files, 500KB each and 2MB total, no symlinks」 | 通过 | 实测 16 文件、95,799 B、最大 23,146 B、16/16 UTF-8、0 symlink（final_report §6） |
| D15 | L96「Runtime artifacts may be binary and are retained independently of final JSON validity」 | 通过 | `presentation.pptx` 与 JSON 同目录保留；负例 validate 失败仍保留 deck 供检查 |
| D16 | L96「Three cases, three repetitions per condition」 | 未验证 | 平台职责；本地做 3 案例顺序 + 同进程 3 次 build（tests `multi_task_sequential`） |
| D17 | L101「实际输入文件和原论文是事实依据；不依据错误的领域标签补造数据」 | 通过（原则+本地） | Hard constraints 第二条；`verify_sources` 拒绝材料外 source；works 材料标注 synthetic |
| D18 | L104「Provided resources and preinstalled tools are listed in environment/resources.yaml」 | 未验证 | SKILL.md §2 要求先读 `environment/resources.yaml`；本地无该文件，未实测解析 |

## E. 组织方具体任务（task.md L107–108）

| # | 条款 | 要求 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| E1 | L108「actual master/layout-based editable template」 | 套用真实母版/版式 | **不通过（本地）** | `build_pptx.py`（共享脚本，V3 要求逐字节复制）使用空白版式 + 文本框；`inspect_template.py` 只能读模板结构，不能填充占位符。若官方案例强制模板，这是最大扣分风险 |
| E2 | L108「actual starting deck where edit/adapt requires one」 | 从起始 deck 改编 | 未实现 | 同上：没有"打开起始 deck 并改页"的脚本路径；SKILL.md 已写明该边界 |
| E3 | L108「fixed audience/time/slide count」 | 按听众/时长/页数约束 | 部分 | `case.json` 的 `max_slides` 被 SKILL.md 要求遵守（4–10 页），works 为 5/6/5 页；audience/duration 只写入 case.json，未机械校验 |
| E4 | L108「full-source/uncertainty rules」 | 全量来源 + 不确定性 | 通过 | 每页 source；`limits`；`render_note` 的 `issues`；报告第 7–8 节列不确定性 |
| E5 | L108「Technical file checks do not certify presentation science or quality」 | 不把文件检查当科学正确 | 通过（声明） | SKILL.md Validation 区分机械检查与人工科学复核；`source_check.note` 注明 mechanical only |

## F. 评分维度（task.md L41–47）

| # | 维度 | 本地能证明的证据 | 缺什么 |
| --- | --- | --- | --- |
| F1 | 实际效果 40 | 3 正向 complete + 1 负向 partial；每页 source 可回溯；pptx 可打开；notes 齐全 | 官方金标准、模板适配、真实渲染、专家科学复核 |
| F2 | 使用增益 25 | 一条命令链 4 个脚本；works 一键重跑；107 条断言；确定性构建 | 与基础 Agent 的 A/B 计时/修改量、白板对照 |
| F3 | 创新增益 15 | 页码+图号 source 锚定、`source_check` 拦截、脚本组装 result、页级 evidence | 与通用 PPT 生成工具的对照实验；创新点量化 |
| F4 | 可靠体验 10 | 非法 JSON→2、空 slides→2、截断 pptx→1、多任务不串、40 页压力 | Harbor 实跑；真实论文/字体环境；平台工具调用 |
| F5 | 生态贡献 10 | SKILL.md + 3 references + 10 可复用脚本 + works/tests | GitHub 公开链接；模板/主题库；外部用户反馈 |

## G. GitHub 附加分（task.md L48、L78–80）

| # | 条款 | 状态 | 说明 |
| --- | --- | --- | --- |
| G1 | L48「提交本题作品的 GitHub 公开链接…评审无需登录即可打开」 | **不通过（待用户提供）** | 未编造 URL |
| G2 | L80「提交目录根路径放置 GITHUB_URL.txt，第一行写链接」 | **不通过（占位）** | `skill/GITHUB_URL.txt` 第一行为 `TBD - no public GitHub URL has been provided...`，在用户替换前不是有效链接 |

## H. 明确未验证清单

1. Harbor Linux 容器实跑（`/input`、`/app/work`、`/app/output`、PyMuPDF、python-pptx、字体）。
2. 官方 3 个隐藏案例的内容与评分金标准。
3. 官方 `output_contract` 的真实字段。
4. `pdf-text-tool` / `ocr-tool` / `office-renderer` / `pdf-render-tool` / `font-discovery` 的实际调用。
5. 真实论文 PDF（双栏、图注、公式、表格、中文）的抽取质量。
6. 模板母版/占位符套用（E1/E2）。
7. GitHub 公开链接与匿名可访问性。
8. 64 请求 / 900 秒预算在真实模型调用下的占用。
