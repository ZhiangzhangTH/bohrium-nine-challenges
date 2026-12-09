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

## 五、风险与预期

- 修改后能否拿到非零分，取决于「路径写法」是否真的是零分主因。若是，应接近其余装置图类题（CH01 70.67、CH03 70.67）；若不是，需要平台侧日志才能进一步定位，而当前拿不到。
- 本次只动 CH04。CH07/CH09 存在相对路径 `skill/scripts/...`，但它们已分别得 64.67/65.67，说明代理能自行定位，**不做改动、不重新提交**，以免用新 attempt 覆盖已得分记录。
- 提交前需用户授权；提交后按既有流程刷新 `attempts_status.json` 并更新 `INDEX.md`。
