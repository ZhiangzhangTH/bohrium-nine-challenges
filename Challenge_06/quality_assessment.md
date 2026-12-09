# 质量自评（按官方五个维度，只列证据与缺证据，不打分）

说明：官方评分由 Harbor 外部验证器结合 3 个隐藏案例、基础 Agent 对照与白板产生。
本文件**不预测分数**，只回答两个问题：本地能证明什么、不能证明什么。所有证据
都可用文末命令复跑。

## 1. 实际效果（官方 40 分：完成度 15 / 正确性 15 / 完整性 5 / 可核验性 5）

### 有何证据

- **完成度**：3 个正向案例全部 `status=complete`，四步退出码 0/0/0/0；负例
  `status=partial` 且带 `limits`（`works/works_manifest.json`）。
- **完整性**：每案例 6 件交付物齐全且非空：`presentation.pptx`（40,790–45,762 B）、
  `evidence.json`、`slides_text.txt`、`preflight.json`、`source_check.json`、
  `result.json`；另有 `render_note.json`。`result.json` 由 `assemble_result.py`
  生成，非手填。
- **页级可回溯**：3 个正向案例共 16 条 `source`，16/16 的 `[Page N]` 与
  `paper.json` 中该行实际所在页一致（`works_manifest.json.locator`，每条
  `page_matches=true`）；14/16 同时带 `Fig`/`Table` 号。
- **来源锚定**：`source_check.json` 对 16 条 source 检查，`n_problems=0`；
  负例准确报出 2 条问题（`missing/UNSPECIFIED source`、
  `source not found in material`）。
- **机械预检**：每个正向案例 5/5 项通过（pptx 可打开、11–13 个文本块、页数
  6/7/6 与 spec 一致、无 UNSPECIFIED）。
- **讲稿分离**：16/16 内容页 `has_notes=true`；notes 写过渡/预判提问，不复述
  bullets（人工抽查 3 个案例）。
- **测试证据**：`tests/run_tests.py` 11 组 107 条断言，包含"每个 slide 标题
  真的出现在 pptx 文本里""页码前缀指向真实页"等端到端断言。

### 缺何证据

- **没有官方 3 个案例与金标准**：works 的论文是 PyMuPDF 生成的合成单栏 PDF，
  无法证明对真实论文的主线抽取与图号还原正确。
- **图号语义未验证**：`verify_sources` 只做字符串包含；tests 证明错误**页码**
  会被拒绝，但没有证明"Fig. 3 真的支撑这句话"。
- **数字搬运无机械保障**：负例中编造的 `4.8 mA/cm2` 没有被脚本拦截
  （`verify_sources` 的数字锚定只覆盖 `panels[].points`）；只能靠模型/人工复核。
- **无真实渲染**：没有 PDF/PNG 预览，无法证明不溢出、字号可读、字体不丢；
  `preflight` 只证明文件结构可打开。
- **模板不保真**：`build_pptx.py` 用空白版式，未套用任何 master/layout；
  若官方案例强制模板，这是实际效果的硬缺口。
- **无专家科学复核**：没有领域专家判断页面结论是否与论文贡献一致。
- **未与基础 Agent 对照**：无法证明"比不加载 Skill 更好"。

## 2. 使用增益（官方 25 分：质量 15 / 效率 5 / 可验证 5）

### 有何证据

- **固定链路**：`verify_sources → build_pptx → validate_outputs --kind pptx →
  assemble_result` 四个脚本，输入一个 `slidespec.json` + 材料，输出 6 件交付物；
  `works/run_works.py` 一条命令重跑 4 个案例并生成 manifest。
- **速度**：stress 实测 build 5 页 deck 1.73 s、40 页 1.67 s、CJK 跨领域 6 页
  1.64 s（`tests/stress_ch06.json`）；verify→build→validate→assemble 四步合计
  约 7.3 s（含 4 次 Python 解释器启动，单步 build 约 1.7 s）。
  （`works/works_run_output.txt` 的脚本耗时未逐项计时，仅 rc 记录）。
- **确定性**：同一 `slidespec.json` 连续 build 两次，`slides_text.txt` 完全一致，
  `evidence.json` 除 `generated_at` 外完全一致；`presentation.pptx` 字节不同
  （zip 内时间戳），但页结构/文本相同。
- **返工前移**：`verify_sources` 在 build 前拦截缺来源/错页码；`validate_outputs`
  在交付前拦截空 deck、截断 pptx、页数不一致；`assemble_result` 消除手填
  result.json 的漏字段。
- **可验证**：107 条断言可重复执行；`shared_hashes.json` 固定脚本版本；
  `works_manifest.json` 记录每个产物的 SHA-256。

### 缺何证据

- **没有 A/B 计时与人工修改量**：没有记录"基础 Agent 做同样论文需要多少轮、
  人工改多少页"，也没有白板对照。
- **没有模板适配耗时数据**：模板场景未实现，无法比较。
- **只在单机单环境跑过**：没有多用户、多 Python 版本、Harbor 的复现记录。
- **没有真实汇报场景**：未证明 12–15 分钟讲述节奏下页数与信息密度合适。

## 3. 创新增益（官方 15 分：新增能力 5 / 方法改进 5 / 创新证据 5）

### 有何证据

- **页码 + 图号绑定的页级证据**：`source` 必须是 `[Page N] <原文行>`，既定位
  页码也携带图/表号；`verify_sources` 用材料原文做机械回查，tests
  `source_page_locator` 证明改错页码会被拒绝。
- **页级证据映射**：`evidence.json` 逐页记录 `slide_index/title/source/
  n_bullets/has_notes`，可直接用于复核"第 3 页引的是不是不存在的图"。
- **脚本化组装 + 渲染诚实分离**：`result.json` 的 `status` 由实际 preflight 与
  source_check 决定；`render_note.json` 单独记录渲染器是否可用，避免把结构
  检查冒充渲染。
- **负例可诊断**：partial 时同时给出 `verification` 失败项与
  `source_anchoring.problems`，能定位到具体页与具体原因。

### 缺何证据

- **没有与现有工具对照**：未与通用 PPT 生成工具、手工排版、其他课题产出做
  同输入比较；"新增能力"只是相对本管线而言。
- **方法本身不新**：本质是"结构化 spec + 确定性渲染 + 字符串锚定"，
  没有提出新的抽取/排版算法。
- **没有量化创新证据**：没有错误率、返工轮次、人工评分等指标。
- **图号语义仍靠模型**：没有实现图注解析或图文对齐，创新点边界止于
  "页码可机械核验"。

## 4. 可靠体验（官方 10 分：调用 3 / 稳定 4 / 异常 3）

### 有何证据

- **调用**：SKILL.md 写清 frontmatter、10 步 Workflow、命令、路径与退出码；
  `references/interface.md` 给出字段表；按文档可从 `slidespec.json` 跑到
  `result.json`（works 即按此执行）。
- **异常路径全部真实跑过**：
  - 非法 JSON → verify/build/validate/assemble 四个脚本均退出 2、无 traceback；
  - 空 slides → build 退出 2，不产 deck；validate 退出 1；
  - 缺 source / 错页码 → verify 退出 1，validate 退出 1，result=partial；
  - 截断 pptx（中段截断、非 zip 标记）→ validate 退出 1，命中
    `pptx opens and contains slide text`；
  - evidence 页数篡改 → validate 退出 1，命中页数检查。
- **多任务**：3 个案例顺序执行 + 同一 Python 进程 3 次 `build()`，case_id 与标题
  各自绑定，无串案（13 条断言）。
- **压力**：40 页长 deck、CJK 跨领域、共享脚本 drift 全部通过（9/9）。
- **失败模式表**：16 行"症状→动作"，覆盖 PDF 加密、扫描版、空文本、图号错位、
  字体缺失、渲染器缺失、页数超限、output 目录混入旧产物。

### 缺何证据

- **Harbor 未实跑**：容器路径、依赖、字体、权限均未知，这是最大可靠性缺口。
- **平台工具未调用**：5 个工具本地都不存在，`renderer_available=false` 只是
  文档处置，未验证真实调用与返回。
- **真实论文未测**：双栏、图注、公式、表格、中文论文的抽取质量未知。
- **字体环境未测**：未在"零 CJK 字体"容器验证换机崩版。
- **并发/中断未测**：未测多进程写同一目录、进程被杀后的半成品。
- **预算未实测**：64 请求 / 900 秒只是写入 SKILL.md，本地脚本不消耗模型请求。

## 5. 生态贡献（官方 10 分：文档 3 / 复用 4 / 分享 3）

### 有何证据

- **文档**：`skill/SKILL.md`（用途、适用/不适用、10 步 Workflow、Validation、
  16 条 Failure modes、Hard constraints、Budget、synthetic 示例）；
  `references/interface.md`（CLI、退出码、字段）；`references/tool_adapters.md`
  （平台工具与缺失处置）；`references/environment.md`（版本、安装、路径、风险）。
- **复用**：10 个脚本与 `Shared_Skills` 逐字节一致（`tests/shared_hashes.json`），
  可被其他题目直接复用；`tests/fixtures`（11 个 JSON）+ `tests/run_tests.py`
  可作为回归题集；`works/` 提供 3 个跨领域合成论文与 1 个负例。
- **可核验**：`works_manifest.json` 记录每案例退出码、locator、文件 SHA-256；
  `tests/shared_hashes.json` 固定脚本快照；`render_note.json` 记录渲染状态。
- **包体合规**：16 个 UTF-8 文本文件、95,799 B、无 symlink，便于直接分发。

### 缺何证据

- **GitHub 公开链接未提供**：`skill/GITHUB_URL.txt` 第一行为 `TBD`，无法获得
  5 分附加分，也无法证明匿名可访问。
- **无 LICENSE / CONTRIBUTING / issue 模板**。
- **无模板库/主题库**：只有空白版式，没有可分享的 master/layout 或配色预设。
- **无外部使用者反馈**：没有第三方按文档独立跑通的记录。
- **无领域案例集**：works 的论文是合成的，不能作为真实汇报素材分享。

## 6. 结论（不打分）

本地能证明：**管线可运行、页级来源可机械回溯、失败可识别、交付完整、
同一 spec 结构可复现**。

本地不能证明：**对官方隐藏案例的科学正确性、模板保真、真实渲染、相对基础
Agent 的增益、Harbor 稳定性、平台工具适配、GitHub 分享**。

最需要补的四件事：Harbor 实跑并调用 `office-renderer` 出预览；模板母版/占位符
适配；真实论文 PDF（双栏/中文）抽取验证；slides bullets 的数字锚定。

## 7. 复现命令

```bash
cd Bohrium_Final_Submission/Challenge_06

# works：4 案例（3 正向 + 1 负向）
python works/run_works.py

# V3 测试：11 组 / 107 断言
python tests/run_tests.py

# 跨题压力：9 项
python ../Final_Benchmark/stress_harness.py \
  --scripts skill/scripts --kind pptx --out tests --label ch06 \
  --shared ../Shared_Skills
```
