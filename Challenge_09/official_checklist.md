# 官方评分点核对表（ppt-710fbc72，V3）

> 依据：`official_tasks/CH09_ppt-710fbc72/task.md` §2 评分维度、§3 交付要求、
> 「Harbor 技术提交约定」、`Official_Checklist/platform_rules.md`。
> 原则：每一条只写「有什么证据 / 缺什么」，未实测的一律标「未验证」，
> 不用自述代替运行结果。

---

## 一、实际效果（40 分）

| 评分点 | 分值 | 本题证据 | 判定 |
|---|---|---|---|
| 任务完成度：把源论文与图表真正套进指定模板，交付可打开、可继续编辑的 pptx | 15 | 4 个案例均生成 `presentation.pptx`（40.9–49.9 KB），python-pptx 可重新打开；每页内容在真实 `p:ph` 中；`works/*/template_inheritance.json` 的 `placeholder_map[]` 记录 `is_placeholder=true` + idx；`tests/run_tests.py` T03 独立回读复核 | **强**（本地）；渲染未验证 |
| 结果正确性：页内文字/数字/图号与源材料一致 | 15 | 每页 `source` 指向 Figure/Table/章节；`source_check.json` 4 案例中 3 个 `all_anchored=true`、负例 `false`；`slides_text.txt` 可逐字比对；数字（428、4.4%、46.1%、42.1%、1,854、82.8/90.1、83.0/83.1、P 值）均来自 Nature 原文摘录（`source_material.txt`） | **强**（锚定层面）；科学正确性不由脚本认证 |
| 结果正确性：母版与版式的继承关系是否**真实发生** | 15（含在上项内） | `slide_layout.name == 目标版式`；`shape.is_placeholder=True`；`placeholder_format.idx` 匹配；页面 `spPr` 无 `<a:xfrm>`；`ftr idx=11`；`sldnum` 域；手写文本框 0。见 `final_report.md` §5.1 | **强**：不再是版式名字符串 |
| 结果完整性：覆盖封面到结论的主要页类型 + 六类要素 | 5 | 封面/章节/单栏/双栏 4 类页；论文主线、页结构、图表引用（Fig./Table 编号）、讲解逻辑（notes）、模板约束（4 版式）、导出渲染（结构侧） | **中—强**：渲染一项未验证 |
| 结果可核验性：源文件、模板、导出件与逐页偏差记录可复跑 | 5 | `template_sha256` / `pptx_sha256`；`works/build_works.py` 一键重跑；`build_log.txt` 逐命令退出码；`template_inheritance.json` 每页 `checks[]` | **强**（无导出件，见下） |

**缺口**：没有 PDF/PNG 导出件，因为本机无 soffice、平台 `office-renderer` 不可用；
「导出件是否与 pptx 渲染一致」无法给证据。

---

## 二、使用增益（25 分）

| 评分点 | 分值 | 本题证据 | 判定 |
|---|---|---|---|
| 质量增益：相同输入/模板/环境下相比基础 Agent 的交付质量 | 15 | 内部对照：V2 主路径每页 `layout='Blank'`（`Bohrium_Round2/Challenge_09/tests/test_output.txt:301-305`），V3 每页为目标版式且占位符 100% 命中；手写文本框从「全部内容」降为 0。**官方基础 Agent 对照由平台生成，本地无法取得** | **中**：有 V2→V3 的前后对照，缺官方 baseline 对照 |
| 效率增益：减少单册排版耗时/返工页数/人工核对 | 5 | 单 deck（4–7 页）端到端 1.5–2 s（`apply_template`），4 案例 < 20 s；核对由 325 条自动断言替代人工逐页点选 | **中**：未做人工计时实验 |
| 增益可验证性：用公平对照证明改善 | 5 | 同一模板、同一 spec、同一环境下的 V2/V3 输出可直接比对（`works/*/template_inheritance.json` vs V2 `test_output.txt`）；差异是结构性的（Blank→真实版式），不是主观描述 | **中—强**：对照是版本间，不是平台白板 |

---

## 三、创新增益（15 分）

| 评分点 | 分值 | 本题证据 | 判定 |
|---|---|---|---|
| 新增能力：基础 Agent/现成模板工具难以稳定实现 | 5 | ① latent placeholder（页脚/页码）materialise：python-pptx 默认**不克隆** DATE/FOOTER/SLIDE_NUMBER，本脚本从版式复制 `p:sp` 并清空 `xfrm`；② 保存后强制回读断言，失败即 `exit 1`；③ `--finalize` 让继承失败单向降级 `status` | **强** |
| 方法改进：内容—版式映射、字号阶梯、批量一致性 | 5 | 版式名 + 占位符 idx 的显式映射；`fit` 溢出估计（CJK 1em / 拉丁 0.55em）+ 阶梯下探（正文 18→16→14，标题 30→28→26→24）+ `needs_split`；双栏左右独立估算；4 版式统一页脚/页码 | **中—强**：溢出为估算，无渲染校准 |
| 创新证据：证明相对已有方案的边界与价值 | 5 | 与 V2 的逐页差异（Blank vs 真实版式）、与共享 `build_pptx.py` 的对照（T04 同时跑两条路径）、T10 证明缺 BODY 时**拒绝**退回文本框 | **中—强** |

---

## 四、可靠体验（10 分）

| 评分点 | 分值 | 本题证据 | 判定 |
|---|---|---|---|
| 调用与易用性：Agent 能正确触发，用户能按说明跑完 | 3 | `SKILL.md` frontmatter `name: ppt-710fbc72` + 触发描述；Workflow 9 步含完整命令；`examples/synthetic_slidespec.json` 最小示例（标注「示例（synthetic）」） | **强** |
| 运行稳定性：不同模板/页数/字体/重复运行 | 4 | 4 案例 4–7 页；同进程 3 连跑（T11）；40 页压力（stress `pptx_long`）；模板变体 full/minimal/no_body | **中—强**：只测了 1 个母版、1 套字体 |
| 异常处理：缺版式/缺占位符/溢出/字体缺失/图表源失效/导出失败 | 3 | exit 2：非法 JSON、空 slides、模板缺失、模板损坏、版式不存在；exit 1：缺 BODY（拒绝 fallback）、继承断言失败、来源缺失；溢出 → `needs_split`；字体/导出 → `renderer_available=false` + 文档 | **强**（本地可测部分） |

---

## 五、生态贡献（10 分）

| 评分点 | 分值 | 本题证据 | 判定 |
|---|---|---|---|
| 文档完整性：模板准备规范、参数含义、导出设置、字体要求、限制与维护 | 3 | `SKILL.md` 含「模板准备规范」「依赖与环境」「Failure modes」「已知限制」；参数/exit code/占位符 idx 全部列明 | **强** |
| 资源可复用性：作品本体、模板适配层、页级金标准、检查脚本可被直接复用 | 4 | `apply_template.py` 与具体模板解耦（按名称+idx）；`make_template.py` 可生成合规模板；`template_inheritance.json` 是页级金标准；10 个共享脚本零改动 | **强** |
| 分享推广价值：可分享的案例/题集/规则/实践经验 | 3 | 4 个真实论文案例（AlphaFold 3）+ 1 个负例 + 14 个测试用例；V2→V3 变更记录可复述 | **中—强**：未公开发布 |

---

## 六、GitHub 公开链接（附加 5 分）

| 项 | 状态 |
|---|---|
| `GITHUB_URL.txt` | **未创建**。本会话没有可公开的仓库地址，按「不编造链接」处理，该项按 0 分计。 |
| 影响 | 只影响附加 5 分，不影响上述 100 分项的证据。 |

---

## 七、交付要求逐条核对（task.md §3）

| 要求 | 状态 | 位置 |
|---|---|---|
| `SKILL.md`：用途、适用条件、调用方式、输入输出、异常处理 | 满足 | `skill/SKILL.md` |
| 运行必需脚本与资源：版本、安装、路径、来源、使用条件 | 满足 | `SKILL.md`「依赖与环境」；脚本自带 docstring |
| 使用与方法说明：完整步骤、关键方法、限制、失败处理、自查 | 满足 | `SKILL.md` Workflow / Validation / Failure modes |
| 最小调用示例（标明示例） | 满足 | `skill/examples/synthetic_slidespec.json`、`synthetic_expected.txt`（均标「示例（synthetic）」） |
| 每案例结构化结果：输入标识、主结果、证据定位、状态、不确定性 | 满足 | `works/*/result.json`（`case_id`、`status`、`files`、`verification`、`source_anchoring`、`template_inheritance`） |
| 可编辑演示文件 + 页级证据映射 + 渲染与版本记录 | 部分 | pptx/evidence/`template_inheritance.json` 有；**渲染记录缺**（无渲染器） |
| `result.json` 含 `case_id` 与 `output_contract` 全部字段 | 满足（本地 contract） | `result.json.output_contract` 原样透传 slidespec；官方隐藏 `output_contract` 未公开，未推测 |
| 提交包只收文本，不含 pptx/pdf/docx | 满足 | `skill/` 14 个文件全为文本；二进制度量在 `works/` |
| 不提交预制答案/正式测试输出 | 满足 | `works/` 是本地证据，不上传；`skill/examples` 明确标 synthetic |
| 不写账号凭证/API Key | 满足 | 全包检索无凭证 |

## 八、平台未公开、本作品不推测的事项

- 官方 3 个固定案例的 `case.json` 结构与 `output_contract` 字段名；
- 官方评分器分档细则与白板内容；
- 官方基础 Agent 在三案例上的实际输出（因此「使用增益」只能给版本间对照）；
- `office-renderer` 在本机的可用性（实测不可用，故 `renderer_available=false`）。
