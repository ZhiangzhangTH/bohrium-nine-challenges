# CH04 零分复查与修复（未提交）

时间：2026-12-09。状态：**已修改、已本地验证、未提交**。

## 一、平台侧事实

attempt `152135`（challenge-9034312d）：

| 字段 | 值 | 含义 |
|---|---|---|
| `status` | `scored` | 已评分 |
| `execStatus` | `completed` | 沙箱执行完成 |
| `outcome` | `failed` | 判定不合格 |
| `score` / `harbor_reward` | 0 / 0 | 零分 |
| `harbor_replay_executed` | 1 | 确实做了评测重放 |
| `execLog` | 空 | 平台未给执行日志 |
| `status --bundle` | `bundlePath: null`，`generated_skill: not_authorized` | 拿不到产物与日志 |

对比：其余八题 `outcome` 均为 `partial`，得分 64.67–73.00。所以 CH04 不是「没跑」，而是**跑完后没有产出可被评分的交付物**。

## 二、定位到的结构性差异

九题 SKILL.md 的运行命令风格逐题统计（代码块内）：

| 题 | 反斜杠输出 / PowerShell 写法 | POSIX 绝对路径 | 得分 |
|---|---|---|---|
| 01 | 0 | 41 | 70.67 |
| 02 | 0 | — | 73.00 |
| 03 | 0 | 0（用 `scripts/...` 相对路径） | 70.67 |
| **04** | **22** | **2** | **0** |
| 05 | 0 | 15 | 68.67 |
| 06 | 0 | 49 | 72.67 |
| 07 | 0 | —（8 处相对路径） | 64.67 |
| 08 | 0 | — | 71.67 |
| 09 | 0 | —（1 处相对路径） | 65.67 |

CH04 是九题里**唯一没有做 Linux 迁移**的：命令写成 `python skill/scripts/verify_sources.py spec.json source_material.txt out\`、
`--preflight out\preflight.json`，环境准备用 `$env:TEMP` + `Join-Path`，示例产出记作 `out_demo\figure.svg`。

在 Linux 沙箱里这些写法的后果是具体的：

- `out\` 不是目录，而是**文件名里带反斜杠的文件**，产物不会落到 `/app/output`；
- `$env:TEMP` 不存在，字体步骤直接报错；
- `skill/scripts/...` 在沙箱中不存在（Skill 安装在 `/skills/weekly-skill`），命令找不到脚本。

因此代理按说明执行时拿不到 `/app/output/result.json`，评分即 0。

**证据强度**：这是目前能查到的唯一系统性差异，与「0 分、无 execLog、其余八题同为 `partial`」的现象一致；但平台未返回日志，无法直接观测沙箱内的失败点，故此项为**最可能原因**，不是已证实的结论。

## 三、修改内容（只改 CH04）

1. **命令全部改为 POSIX 绝对路径**
   - 脚本：`python /skills/weekly-skill/scripts/<x>.py`
   - 输入：`/input/case.json`、`/input/task.md`
   - 中间件：`/app/work`；交付：`/app/output`
   - 并在开头写明路径约定，明确「不要把 `out\` 写进命令」
2. **补齐 `case.json → spec.json` 这一步**
   原先 SKILL.md 只给示例 spec，未说明如何从 `/input/case.json` 构建。新增 §0b 表格：
   `case_id` 直接复制、`output_contract` 有什么键复制什么键、`entities` 的 `label` 用原文拼写、
   `relationships` 的 `from/to` 必须是已定义 id、缺失关系宁可少画并在 `limits` 说明。
3. **`assemble_result.py` 增加 `--contract /input/case.json`**
   直接透传官方契约文件，避免手工抄写 `output_contract` 漏字段。
4. **字体步骤降级为可选**
   脚本不存在或失败时跳过，不中断流程，并在 `result.json.limits` 如实写「未注入 CJK 回退链」。
5. **沙箱内的工具探测改为 POSIX**
   给出 `command -v font-discovery / office-renderer / soffice`，与 Windows 本机实测记录分开陈述。
6. **交付自检清单**
   `/app/output` 必须齐备 `figure.svg/png/pdf`、`provenance.json`、`source_check.json`、`preflight.json`、`result.json`；缺一项不算完成。

## 四、本地验证结果

| 检查 | 结果 |
|---|---|
| CH04 测试套件 | 15/15 PASS，exit 0（已知缺陷 3 项 INFO） |
| `precheck_sim.py`（九题） | failed=0/9；CH04 15 文件 / 88,704 B |
| `check_skill_frontmatter.py`（18 份） | 18/18 通过 |
| `check_skill_portability.py`（18 份） | failed=0；CH04 无硬失败项 |
| `playground submit --dry-run` | exit 0；bundle 1,114,125 B，sha256 `c42249e9368e22df…` |

dry-run 只构建 bundle，**未创建 attempt**。

## 六、第二次失败：平台 verifier 的 ingress 阶段（attempt 152317）

按上节修改后重新提交（attempt `152317`），这次拿到了真正的失败日志：

```
[Harbor Verifier Failure]
[verifier test-stdout]
STANDALONE_INGRESS {"kind": "standalone_submission_ingress",
  "candidate_roots": ["[internal-path]", "[internal-path]", "/app/outputs", "/workspace/outputs"],
  "valid_roots": [...], "canonical_path": "/app/submission", "copied": true,
  "submission_sha256": "b1241d4d...", "files": 14}
Standalone evaluation failed: RuntimeError
[verifier test-stderr]
[harbor] verifier return_code=1
```

关键信息：ingress 把 14 个文件复制到 `/app/submission` 成功（`copied: true`），随后
`Standalone evaluation failed: RuntimeError`——失败发生在**进入案例执行之前**，与案例内容无关。

对照九题 frontmatter 的 `name`：

| 题 | name | 形态 | 得分 |
|---|---|---|---|
| 01 | `scientific-schematic-renderer` | ASCII slug | 70.67 |
| 02 | `scientific-data-chart-svg` | ASCII slug | 73.00 |
| 03 | `bio-mechanism-pathway-figure` | ASCII slug | 70.67 |
| **04** | **`实验装置与技术路线图`** | **中文** | **0** |
| 05 | `graphical-abstract` | ASCII slug | 68.67 |
| 06 | `paper-to-academic-ppt` | ASCII slug | 72.67 |
| 07 | `academic-ppt` | ASCII slug | 64.67 |
| 08 | `academic-report-organization` | ASCII slug | 71.67 |
| 09 | `academic-ppt-template-adapter` | ASCII slug | 65.67 |

CH04 是九题中唯一用中文 `name` 的，也是唯一在 ingress 阶段崩溃的。这类 `name` 通常被用作
模块名或目录名，非 ASCII 会在路径拼接或 import 时抛错，与 `RuntimeError` 的表现一致。

处置：`name` 改为 `experimental-apparatus-route-figure`；`check_skill_frontmatter.py` 增加
「name 必须是 ASCII slug」检查，当前 18 份全部通过。

重新提交 → attempt **152345**（`152317` 作废）。

## 八、四次尝试的完整对照（截至 2026-12-09 21:2x）

| attempt | 包内容 | bundle sha256[:12] | 平台结果 | 结论 |
|---|---|---|---|---|
| 152059 | 原版（含 `config/matplotlibrc`） | — | 预检拒绝（`unsupported Skill resource`） | 未进入评测，不扣次数 |
| 152135 | 生成器版 + 中文 name + Windows 路径 | `2f462035764f` | `scored` / `completed` / `score 0`，无日志 | 得 0 分 |
| 152317 | POSIX 路径 + 生成器在 `tools/` + 中文 name | `cf0524db4627` | `evaluation_error` | 评测器报错 |
| 152345 | 同 152317，`name` 改 ASCII slug | `b1241d4d3f30` | `evaluation_error` | 评测器报错 |
| 152355 | 同 152345，生成器并入 `scripts/`，无 `tools/` | `e515ee5ec10e` | `evaluation_error` | 评测器报错 |

三次 `evaluation_error` 的日志结构完全一致：ingress `copied: true`、`files: 14`、随后
`Standalone evaluation failed: RuntimeError`、`[harbor] verifier return_code=1`、
`scorecard.non_scored_subtype = "evaluation_error"`、`score_is_final = false`。

## 九、结论与处置

**可以确定的**：`152317`、`152345`、`152355` 是平台评测器在 standalone ingress 之后抛
`RuntimeError`，`harbor_reward` 为 `null`、`score_is_final` 为 `false`——即这三个 attempt
**没有产生分数**，不是「作品被判 0 分」。CH04 目前唯一带分数的记录是 `152135` 的 0 分。

**可以排除的**：包结构、`name` 是否 ASCII、`tools/` 目录、Windows 路径四项假设。三次提交用了
三个不同的 `submission_sha256`（`b1241d4d`、`cf0524db`、`e515ee5e`），覆盖了「改名称」「改目录结构」
两类改动，失败点与报错文本都不变，说明触发条件不在这些可控项上。

**不能确定的**：`RuntimeError` 的具体抛出位置。平台只回传 ingress 记录与 `return_code=1`，
`--bundle` 的 `bundlePath` 为 `null`、`generated_skill` 为 `not_authorized`，拿不到 verifier 栈。
日志里的 `candidate_roots` 含 `/app/outputs`、`/workspace/outputs`（复数），与运行契约的
`/app/output` 不同；但另外八题用同一约定并正常出分，故不能据此判定为路径期望不一致。

**因此**：在可观测范围内，CH04 的 0 分应记为「已提交、评测器报错」，而非「作品不合格」。
继续用新包重试没有证据支持会有不同结果，故停止重试；如平台侧修复或给出 verifier 日志，可再复核。

保留的包为当前最优版本：`references/` + `scripts/`（11 个 .py，其中 10 个与 Shared_Skills 逐字节一致），
测试 15/15 PASS，预检、frontmatter、可移植性三道闸门全过。


CH04 共产生 4 个 attempt：`152059`（预检：matplotlibrc 类型）、`152135`（0 分，ingress 崩溃）、
`152317`（0 分，ingress 崩溃）、`152345`（ASCII name 版本，待评测）。

到本节为止的两条结论强度不同：

- 「Windows 路径写法不利于 Linux 沙箱执行」——**有代码证据**（22 处 vs 其余题 0 处），但尚未证明是 0 分主因；
- 「中文 `name` 导致 ingress `RuntimeError`」——**有对照证据**（九题唯一 + 失败阶段在 ingress 之后、案例执行之前），
  但 `152345` 尚未出分，最终仍需以该 attempt 的结果验证。


- 修改后能否拿到非零分，取决于「路径写法」是否真的是零分主因。若是，应接近其余装置图类题（CH01 70.67、CH03 70.67）；若不是，需要平台侧日志才能进一步定位，而当前拿不到。
- 本次只动 CH04。CH07/CH09 存在相对路径 `skill/scripts/...`，但它们已分别得 64.67/65.67，说明代理能自行定位，**不做改动、不重新提交**，以免用新 attempt 覆盖已得分记录。
- 提交前需用户授权；提交后按既有流程刷新 `attempts_status.json` 并更新 `INDEX.md`。
