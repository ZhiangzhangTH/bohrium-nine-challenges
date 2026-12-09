# case_ml_group — speaker notes

- audience: 机器学习 / 计算方法组会成员，熟悉 GNN 与训练流程，不需要材料学背景铺垫
- duration: 20 min / 6 content pages
- narrative: 问题→方法（飞轮）→规模→验证→外溢能力→结论

## Slide 1 — title slide
GNoME：用主动学习把稳定性预测变成可扩展的发现引擎（计算方法组会版）

## Slide 2 — 材料发现长期受限于试错，ML 此前无法可靠预测凸包稳定性

**claim**: 材料发现长期受限于试错，ML 此前无法可靠预测凸包稳定性

**evidence_strength**: 强

**source**: Although data-driven methods that aid in further materials discovery have been pursued, thus far, machine-learning techniques have been ineffective in estimating stability (decomposition energy) with respect to the convex hull of energies from competing phases.

**notes**:

```text
【讲解要点】
1. 20 分钟组会，听众熟悉 GNN，背景只讲“瓶颈在哪”，不铺垫材料学常识。
2. 三个事实对齐缺口：数据库规模、既往 ML 的失败点、统一重算后的基数。
3. 本页唯一主张：缺口不是算力，而是稳定性判别精度。
【证据强度】强：原文对既有方法的评述 + ICSD 统计。
【问答口径】
Q1: “分类/回归做稳定性不是早就有了吗？” → A: 原文明确指出 ML 预测凸包分解能此前无效，命中率只有 1% 量级，这正是 GNoME 要解决的。
Q2: “48,000 是什么口径？” → A: 作者按统一设置重算的计算稳定材料数，不是实验已合成数。
```

## Slide 3 — GNoME 用六轮「生成→GNN 过滤→DFT 回算」主动学习飞轮替代单次训练

**claim**: GNoME 用六轮「生成→GNN 过滤→DFT 回算」主动学习飞轮替代单次训练

**evidence_strength**: 强

**source**: The energy of the filtered candidates is computed using DFT, both verifying model predictions and serving as a data flywheel to train more robust models on larger datasets in the next round of active learning.

**notes**:

```text
【讲解要点】
1. 把方法讲成闭环而不是单个模型：生成器负责多样性，GNN 负责廉价筛选，DFT 负责真值与再训练。
2. hit rate 的定义要讲清：预测为稳定的候选中被 DFT 确认的比例，不是召回率。
3. 本页唯一主张：增益来自“数据飞轮 + 六轮迭代”的系统，而不是一次监督训练。
【证据强度】强：方法描述与逐轮指标均有原文支撑。
【问答口径】
Q1: “为什么不直接上更大的模型？” → A: 架构在早期就固定，后续主要收益来自数据规模与迭代；21 vs 28 meV atom−1 只是起点差异。
Q2: “算力成本多大？” → A: 原文只给“hundreds of millions 次第一性原理计算”的量级，没有 GPU·h 明细，复现要按这个量级评估。
```

## Slide 4 — 规模收益是 381,000 个新凸包条目，稳定晶体总数达到 421,000

**claim**: 规模收益是 381,000 个新凸包条目，稳定晶体总数达到 421,000

**evidence_strength**: 强

**source**: In particular, GNoME models found 2.2 million crystal structures stable with respect to the Materials Project. Of these, 381,000 entries live on the updated convex hull as newly discovered materials.

**notes**:

```text
【讲解要点】
1. 先拆清两个数：2.2 million 是相对旧凸包稳定，381,000 是互相竞争后留在新凸包上的条目。
2. 421,000 = 原有基数 + 381,000 新条目，是“总量”口径。
3. 本页唯一主张：发现规模是数量级扩张，而非在旧库上做增量。
【证据强度】强：DFT-PBE 凸包计算，口径在原文写明。
【问答口径】
Q1: “2.2 million 和 381,000 差这么多，是不是夸大一？” → A: 不是同一口径；前者相对旧凸包，后者是新凸包上的净新增，原文两处都给了。
Q2: “稳定等于可合成吗？” → A: 不等于，合成性在原文结论里仍是 open problem，下一页讲验证。
```

## Slide 5 — 独立验证支持可信度，但实验覆盖只有 736 个结构，不能当作成功率

**claim**: 独立验证支持可信度，但实验覆盖只有 736 个结构，不能当作成功率

**evidence_strength**: 中

**source**: Of the experimental structures aggregated in the ICSD, 736 match structures that were independently obtained through GNoME.

**notes**:

```text
【讲解要点】
1. 验证分两条线：回溯性实验匹配（736）与更精确泛函复核（84% / 86.8%）。
2. 强调 736 是独立发生的实验匹配数，不是按 381,000 抽样的成功率。
3. 本页唯一主张：证据支持“大多数预测站得住”，但不支持“合成可行”。
【证据强度】中：计算复核较强，实验为回溯匹配、非前瞻合成。
【问答口径】
Q1: “736 相对 381,000 是不是太低？” → A: 两者不是同一分母；736 是他人独立合成的结果被检索到，不能据此估计成功率。
Q2: “r2SCAN 复核说明什么？” → A: 换更精确泛函后多数仍稳定，但确有部分条目翻转，说明泛函误差真实存在。
```

## Slide 6 — 外溢产物是可零样本使用的 MLIP：623 个未见组成上的离子导体分类

**claim**: 外溢产物是可零样本使用的 MLIP：623 个未见组成上的离子导体分类

**evidence_strength**: 中

**source**: We use GNoME potentials pretrained on datasets of increasing size in molecular-dynamics simulations on 623 never-before-seen compositions.

**notes**:

```text
【讲解要点】
1. 这条线对组会最有借鉴价值：同一批 DFT 弛豫数据还能预训练通用势。
2. zero-shot 的定义要讲准：训练数据不含 AIMD，直接在 AIMD 分布上评估。
3. 本页唯一主张：数据飞轮的外溢收益是通用 MLIP，而不只是晶体清单。
【证据强度】中：基准测试充分，但离子电导仍是计算预测、非实验测量。
【问答口径】
Q1: “zero-shot 是怎么定义的？” → A: 预训练只用了弛豫轨迹，评估数据来自 AIMD，且包含未见组成、熔融结构与空位。
Q2: “528 个导体验证过吗？” → A: 是计算筛选候选，不是实测电导；原文把高通量筛选与实验验证分开表述。
```

## Slide 7 — 组会结论：可复用的是数据飞轮与稳定性判别，不是某个 GNN 结构

**claim**: 组会结论：可复用的是数据飞轮与稳定性判别，不是某个 GNN 结构

**evidence_strength**: 中

**source**: Some open problems remain for the transition of findings in applications, including a greater understanding of phase transitions through competing polymorphs, dynamic stability arising from vibrational profiles and configurational entropies and, ultimately, synthesizability.

**notes**:

```text
【讲解要点】
1. 给组会的可执行结论：先复用“稳定性判别 + 主动学习回路”，不要先复刻通用大模型。
2. 明确边界：论文证明的是计算稳定性与筛选能力，不是合成与器件。
3. 收尾给出下一步：在小体系上复现回路，再迁移到本组关注的化学空间。
【证据强度】中：结论为综合判断，且包含作者自述的 open problems。
【问答口径】
Q1: “组里能直接复现吗？” → A: 模型代码不是主要门槛，数据规模与 DFT 预算才是；建议先小体系复现主动学习回路。
Q2: “最值得跟进什么？” → A: 把稳定性判别接到自己的候选生成器，并设计小规模 DFT 回算验证闭环。
```

