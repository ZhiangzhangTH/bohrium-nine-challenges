# case_materials_exp — speaker notes

- audience: 材料合成与表征方向合作者，熟悉化学与表征、不熟悉 GNN 训练细节
- duration: 15 min / 5 content pages
- narrative: 交付物是什么→验证到哪一步→可筛选清单→风险与缺口→合作建议

## Slide 1 — title slide
GNoME 稳定晶体库：实验合作者能直接用什么、还缺什么（材料实验组版）

## Slide 2 — 这不是合成论文：交付物是 421,000 个计算稳定晶体和可筛选清单

**claim**: 这不是合成论文：交付物是 421,000 个计算稳定晶体和可筛选清单

**evidence_strength**: 强

**source**: Stable discoveries that are on the final convex hull will be made available to screen for technological applications, as we demonstrate for layered materials and solid-electrolyte candidates.

**notes**:

```text
【讲解要点】
1. 15 分钟实验组会，先划清交付边界：论文交付的是计算条目与筛选能力，不是合成配方。
2. 用“候选池扩大”而不是“发现新材料”来描述价值，避免实验同事误解。
3. 本页唯一主张：这是一份可筛选的计算清单，能不能做要回到实验判断。
【证据强度】强：发现规模来自 DFT 凸包计算，原文口径明确。
【问答口径】
Q1: “有没有现成 CIF 可以下载？” → A: 原文说最终凸包上的稳定条目会开放用于筛选，具体下载接口不在本文，需要查配套数据与后续发布。
Q2: “和 Materials Project 是什么关系？” → A: 以 MP/OQMD 等快照为基础扩展，凸包是相对这些竞争相计算的。
```

## Slide 3 — 「计算稳定」不等于「已合成」：独立实验匹配只有 736 个结构

**claim**: 「计算稳定」不等于「已合成」：独立实验匹配只有 736 个结构

**evidence_strength**: 中

**source**: Of the experimental structures aggregated in the ICSD, 736 match structures that were independently obtained through GNoME.

**notes**:

```text
【讲解要点】
1. 这一页是实验同事最需要听的：验证是“回溯匹配”，不是“前瞻合成”。
2. 结构匹配率高说明预测结构可信，但不说明能量上可合成、更不说明工艺可行。
3. 本页唯一主张：计算稳定性只完成第一层筛选，合成仍是开放问题。
【证据强度】中：实验为独立发生的回溯匹配，计算复核较强但仍有泛函误差。
【问答口径】
Q1: “736 是合成成功率吗？” → A: 不是；它是他人独立合成的结构被检索到并与 GNoME 条目匹配的数量，分母不是 381,000。
Q2: “r2SCAN 复核后翻转的条目怎么办？” → A: 说明泛函误差会改变判定，实验前应对目标条目做更高精度复核，而不是照单全做。
```

## Slide 4 — 按应用筛出的清单已可用：层状约 52,000、Li 离子导体 528

**claim**: 按应用筛出的清单已可用：层状约 52,000、Li 离子导体 528

**evidence_strength**: 中

**source**: Methods from previous studies suggest that approximately 1,000 layered materials are stable compared with the Materials Project, whereas this number increases to about 52,000 with GNoME-based discoveries.

**notes**:

```text
【讲解要点】
1. 把清单翻成实验语言：层状材料适合剥离/薄膜，Li-ion 导体适合做固态电解质筛选。
2. 强调这些数字来自稳定性 + 组成/元素过滤，不包含空气稳定性、成本、工艺。
3. 本页唯一主张：清单规模已足以支撑小批实验，但仍需二次筛选。
【证据强度】中：筛选结果可复核，未做器件或电化学实测。
【问答口径】
Q1: “52,000 个都能做吗？” → A: 不能；稳定性只是第一层，需叠加可合成性、空气稳定性、元素成本等实验约束。
Q2: “528 的筛选条件是什么？” → A: 原文用排除过渡金属、锂分数等 holistic 过滤，细节在方法部分，不是单一阈值。
```

## Slide 5 — 两个必须提前告知实验端的风险：凸包会被推翻，动力学与可合成性未验证

**claim**: 两个必须提前告知实验端的风险：凸包会被推翻，动力学与可合成性未验证

**evidence_strength**: 强

**source**: Some open problems remain for the transition of findings in applications, including a greater understanding of phase transitions through competing polymorphs, dynamic stability arising from vibrational profiles and configurational entropies and, ultimately, synthesizability.

**notes**:

```text
【讲解要点】
1. 先讲凸包是动态的：新发现会改变竞争相，今天的稳定条目明天可能被挤出。
2. 再讲三类未验证：多晶型竞争、动力学稳定性、构型熵，最后落到可合成性。
3. 本页唯一主张：这些风险是作者明确写出的 open problems，不是外部质疑。
【证据强度】强：局限由作者在结论中明确陈述。
【问答口径】
Q1: “那还值得做吗？” → A: 值得做的是高先验候选，用实验快速证伪；不要把计算稳定当作合成保证。
Q2: “怎么排优先级？” → A: 优先有同原型实验先例、元素便宜、结构简单的条目——这是建议，不是论文结论。
```

## Slide 6 — 合作建议：先做小批可合成性筛查，再谈器件级验证

**claim**: 合作建议：先做小批可合成性筛查，再谈器件级验证

**evidence_strength**: 弱

**source**: Clustering by means of prototype analysis supports the diversity of discovered crystals with GNoME, leading to more than 45,500 novel prototypes in Fig. 2c (a 5.6 times increase from 8,000 of the Materials Project)

**notes**:

```text
【讲解要点】
1. 把合作拆成接口：计算方交付候选 CIF + 复核记录，实验方做合成与表征。
2. 建议先小批（按本组表征通量定），用失败案例反推筛选规则，而不是一次铺开。
3. 本页唯一主张：合作应从可证伪的小批开始，而不是直接做器件。
【证据强度】弱：本页是合作建议，论文没有实验通量或器件结论。
【问答口径】
Q1: “一批做多少？” → A: 论文没有给实验通量建议，需要按本组合成与表征能力定；建议先做能完整表征的小批。
Q2: “谁负责计算复核？” → A: 计算方做 r2SCAN/AIMD，实验方做合成与表征，交接物是候选结构 + 复核记录。
```

