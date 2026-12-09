# case_review_board — speaker notes

- audience: 交叉学科评审 / 基金委员会，具备科研判断力但不熟悉材料计算与 GNN 细节
- duration: 12 min / 4 content pages
- narrative: 问题与边界→方法创新→证据强度审计→结论与投入建议

## Slide 1 — title slide
GNoME 评审版：创新在范式，证据强度需要分层看

## Slide 2 — 评审先分清边界：这项工作解决稳定性判别，不解决材料制备

**claim**: 评审先分清边界：这项工作解决稳定性判别，不解决材料制备

**evidence_strength**: 强

**source**: Although data-driven methods that aid in further materials discovery have been pursued, thus far, machine-learning techniques have been ineffective in estimating stability (decomposition energy) with respect to the convex hull of energies from competing phases.

**notes**:

```text
【讲解要点】
1. 12 分钟评审陈述，第一页先定边界，避免评审把“计算条目”误读成“已实现材料”。
2. 创新点的靶子是“稳定性判别”这一具体瓶颈，不是泛泛的“AI for science”。
3. 本页唯一主张：工作范围是筛选器，不是制备或器件。
【证据强度】强：缺口与范围均由原文明确陈述。
【问答口径】
Q1: “和 Materials Project 有何不同？” → A: MP 是高通量 DFT 数据库；GNoME 是学习型稳定性判别器 + 主动学习生成器，并扩展了凸包。
Q2: “新颖性到底在哪？” → A: 在于规模化稳定性判别与数据飞轮，而不是单个网络结构。
```

## Slide 3 — 创新点：六轮 DFT 主动学习把 hit rate 从 1% 量级推到 >80%（结构）/33%（仅成分）

**claim**: 创新点：六轮 DFT 主动学习把 hit rate 从 1% 量级推到 >80%（结构）/33%（仅成分）

**evidence_strength**: 强

**source**: Final ensembles of GNoME models improve to a prediction error of 11 meV atom−1 on relaxed structures and hit rates of greater than 80% and 33%, respectively, clearly showing the benefits of scale.

**notes**:

```text
【讲解要点】
1. 用“前后对照”讲创新：同一任务上命中率从 1% 量级提升到 >80%（结构输入）与 33%（仅成分）。
2. 强调方法组合：生成器、GNN 判别、DFT 真值三者闭环，缺一不可。
3. 本页唯一主张：创新是可复现的范式改进，而非单点指标。
【证据强度】强：有逐轮指标与对照，但对照任务并非完全同一数据划分。
【问答口径】
Q1: “1% 的对照可比吗？” → A: 原文给出的是既往工作的参照，任务与数据划分不完全相同，评审时应把它当作量级对照而非严格 A/B。
Q2: “33% 算什么水平？” → A: 仅用成分输入的命中率，低于结构输入，但远高于既往 1% 量级。
```

## Slide 4 — 证据强度分层：发现规模强、计算复核中强、实验与合成性弱

**claim**: 证据强度分层：发现规模强、计算复核中强、实验与合成性弱

**evidence_strength**: 中

**source**: Of the experimental structures aggregated in the ICSD, 736 match structures that were independently obtained through GNoME.

**notes**:

```text
【讲解要点】
1. 这是评审最关心的一页：把证据按“计算规模 / 计算复核 / 实验 / 应用”分层，而不是给一个笼统结论。
2. 实验层的 736 是回溯匹配，能证明“存在性”，不能证明“成功率”。
3. 本页唯一主张：结论强度应随证据层变化，不能整体外推。
【证据强度】中：本页是证据审计，不产生新结果。
【问答口径】
Q1: “736 个实验验证够不够？” → A: 作为存在性验证够，作为成功率或可合成性证据不够。
Q2: “为什么说实验层弱？” → A: 回溯匹配、非前瞻合成，且论文没有给出合成路线。
```

## Slide 5 — 结论：值得继续投入的是候选库与主动学习范式，不是「已可商用材料」

**claim**: 结论：值得继续投入的是候选库与主动学习范式，不是「已可商用材料」

**evidence_strength**: 中

**source**: we find 528 promising Li-ion conductors among GNoME discoveries, a 25 times increase compared with the original study.

**notes**:

```text
【讲解要点】
1. 结论分两层：可转化资产（候选清单）与可复用范式（主动学习回路）。
2. 明确不建议的表述：不能说“已发现 2.2 million 种可商用材料”。
3. 本页唯一主张：投入应指向候选验证与范式复用，而非继续堆算力。
【证据强度】中：结论为综合判断；528 与 52,000 分别见 [S25] 与 [S24]。
【问答口径】
Q1: “能不能说发现了 2.2 million 种新材料？” → A: 应说 2.2 million 条相对旧凸包稳定、381,000 条进入新凸包；“材料”需实验支撑。
Q2: “资助建议是什么？” → A: 建议支持候选的实验验证与独立复现，而不是只支持更大规模计算——这是本页建议，不是论文结论。
```

