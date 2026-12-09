# 关系语法与判定顺序（Relationship grammar）

本文件是 `SKILL.md` 的「关系抽取与类型映射」/「视觉语法」的展开版，供人工/Agent 在写 `spec.json` 前逐条对照。
它只规定「文字 → 边类型」的映射与判定顺序，不提供生物学事实本身。

## 1. 判定顺序（先方向，后类型，再证据）

1. **定端点**：这条边从哪个实体指向哪个实体？`from` 是作用者/上游，`to` 是被作用者/下游。
   材料只写「A 与 B 相关」而没有方向时：查来源（KEGG/Reactome/UniProt）确认；仍无法确认则
   **不画这条边**，在 `limits` 里写「方向未定，未画」。
2. **定类型**：按本文第 2 节的措辞表映射；一个句子含多层语义时拆成多条边或选证据最强的一条。
3. **定证据**：把该条边的来源写到 `source`，并确保同一字符串能在 `source_material.txt`
   中找到（`verify_sources.py` 会按去空白子串匹配）。
4. **定端点样式**：只由 `type` 决定，不允许手工改色/改端点；见本文第 3 节。

## 2. 措辞 → 类型

| 材料措辞 | type | 说明 |
|---|---|---|
| activates, promotes, induces, increases, upregulates, 激活, 促进, 上调 | `activates` | 功能增强 |
| inhibits, suppresses, represses, decreases, downregulates, blocks, 抑制, 阻遏, 下调, 阻断 | `inhibits` | 功能减弱 |
| binds, interacts with, associates with, forms complex with, 结合, 相互作用 | `binds` | 物理结合，无方向语义（仍保留 from→to 以记录主体） |
| phosphorylates, 磷酸化 | `phosphorylates` | 共价修饰的一种 |
| ubiquitinates, acetylates, methylates, modifies, 泛素化, 乙酰化, 修饰 | `modifies` | 一般修饰 |
| transports, translocates, imports, exports, 转运, 转位, 入核, 出核 | `transports` | 跨区室/跨膜移动 |
| leads_to, converts_to, produces, flows_to, 转化为, 生成, 流向 | `leads_to` / `converts_to` | 通路流/代谢转化 |

## 3. 视觉语法（固定，不可覆盖）

| type | 颜色 | 线型 | 端点 |
|---|---|---|---|
| activates | `#2e7d32` | 实线 | 箭头 |
| inhibits | `#c62828` | 实线 | 短杠（bar） |
| binds | `#455a64` | 实线 | 无 |
| phosphorylates / modifies | `#6a1b9a` | 虚线 | 箭头 |
| transports | `#00695c` | 点线 | 箭头 |
| leads_to / converts_to | `#37474f` | 实线 | 箭头 |

图例文字由 `spec.legend` 给出，键集合必须与图面实际 type 集合完全相等。

## 4. 容易画错的四种情况

1. **磷酸化 + 抑制**：A 磷酸化 B 并使 B 失活。若只画一条边，选与结论更相关的那条，
   并在 `source` 写清「磷酸化导致失活」；若两条都画，必须分别有来源，否则会出现
   「同一对节点两条边、读者无法判断哪条是机制」。
2. **反馈环**：反馈边（如 SOCS1⊣JAK1、ERK⊣RAF1）方向是「下游 → 上游」，不要画成
   「上游 → 下游」；抑制 bar 必须落在被抑制的上游节点一侧。
3. **转运 vs 激活**：`NFE2L2 → 细胞核` 是 `transports`（位置变化），不是 `activates`；
   核内的转录激活要另画 `NFE2L2 → HMOX1`。
4. **结合 vs 激活**：受体结合配体是 `binds`；受体激活下游激酶才是 `activates`。
   把 `binds` 画成箭头会暗示信号方向，属于过度解读。

## 5. 本交付中的三个正向案例（可作为写法参照）

| 案例 | 结构 | 用到的 type | 关键点 |
|---|---|---|---|
| `works/case_tgfb_smad` | 线性 + 一支抑制（SKI⊣SMAD2/3） | binds, phosphorylates, activates, inhibits | 受体→R-SMAD→SMAD4→靶基因的方向；SKI 是辅阻遏物 |
| `works/case_jak_stat_feedback` | 负反馈环（STAT1→SOCS1⊣JAK1） | binds, activates, phosphorylates, inhibits | 反馈边方向与 bar 端点；5 节点 spring 布局 |
| `works/case_nrf2_keap1` | 多区室（胞质→核→ARE 靶基因） | inhibits, binds, modifies, transports, activates | 泛素化=modifies；入核=transports；区室是独立节点 |

每个案例的 `provenance.json` 列出逐元素来源，`source_check.json` 给出锚定结果，
`preflight.json` 给出机械检查的 required/measured。
