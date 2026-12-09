# 来源核对记录（2026-12-09）

本文件记录 V3 夹具中每个数据库标识符的核对方式与结果。核对通过 HTTP API 完成，
只确认「标识符存在、名称与物种匹配」，**不**等于逐条确认机制因果；机制语句由作者依据
通路注释整理，属人工判断（见 `works/README.md`「已知限制」第 5 条）。

## 1. UniProt（rest.uniprot.org/uniprotkb/search，fields=accession,id,protein_name）

| 标识符 | 返回 Entry Name | 用于 |
|---|---|---|
| P01137 | TGFB1_HUMAN（Transforming growth factor beta-1 proprotein） | case_tgfb_smad |
| P37173 | TGFR2_HUMAN（TGF-beta receptor type-2） | case_tgfb_smad |
| P36897 | TGFR1_HUMAN（TGF-beta receptor type-1） | case_tgfb_smad |
| Q15796 | SMAD2_HUMAN（SMAD family member 2） | case_tgfb_smad |
| P84022 | SMAD3_HUMAN（SMAD family member 3） | case_tgfb_smad |
| Q13485 | SMAD4_HUMAN（SMAD family member 4） | case_tgfb_smad |
| P12755 | SKI_HUMAN（Ski oncogene） | case_tgfb_smad |
| O95863 | SNAI1_HUMAN（Zinc finger protein SNAI1） | case_tgfb_smad |
| P01579 | IFNG_HUMAN（Interferon gamma） | case_jak_stat_feedback |
| P15260 | INGR1_HUMAN（Interferon gamma receptor 1） | case_jak_stat_feedback |
| P23458 | JAK1_HUMAN（Tyrosine-protein kinase JAK1） | case_jak_stat_feedback |
| P42224 | STAT1_HUMAN（Signal transducer and activator of transcription 1） | case_jak_stat_feedback |
| O15524 | SOCS1_HUMAN（Suppressor of cytokine signaling 1 / JAK-binding protein） | case_jak_stat_feedback |
| Q14145 | KEAP1_HUMAN（Kelch-like ECH-associated protein 1） | case_nrf2_keap1 |
| Q13618 | CUL3_HUMAN（Cullin-3） | case_nrf2_keap1 |
| Q16236 | NF2L2_HUMAN（Nuclear factor erythroid 2-related factor 2） | case_nrf2_keap1 |
| P09601 | HMOX1_HUMAN（Heme oxygenase 1） | case_nrf2_keap1 |
| P15559 | NQO1_HUMAN（NAD(P)H dehydrogenase [quinone] 1） | case_nrf2_keap1 |

注：O60674（JAK2）也核对通过（JAK2_HUMAN），但 V3 的 JAK-STAT 夹具为 5 节点布局，
未把 JAK2 画入图；材料边界说明已注明。

## 2. KEGG（rest.kegg.jp/get/...）

| 标识符 | 返回 NAME | 用于 |
|---|---|---|
| hsa04350 | TGF-beta signaling pathway - Homo sapiens (human) | case_tgfb_smad |
| hsa04630 | JAK-STAT signaling pathway - Homo sapiens (human) | case_jak_stat_feedback |

hsa04350 描述原文可支撑的句子（摘录）：
- "TGF-beta family member binds to the Type II receptor and recruits Type I"
- "the Type II receptor phosphorylates and activates Type I"
- "The Type I receptor, in turn, phosphorylates receptor-activated Smads (R-Smads: Smad2, Smad3...)"
- "Once phosphorylated, R-Smads associate with the co-mediator Smad, Smad4, and the heteromeric
  complex then translocates into the nucleus"
- "In the nucleus, Smad complexes activate specific target genes"

hsa04630 基因表中列出 IFNG、IFNGR1、JAK1、JAK2、STAT1、SOCS1；描述原文：
"STATs are activated by members of the JAK family of tyrosine kinases"。
SOCS1 的"结合并抑制 JAK1"由 UniProt O15524（JAK-binding protein / SSI-1）支撑。

## 3. Reactome（reactome.org/ContentService/data/query/R-HSA-9755511）

返回：`displayName: "KEAP1-NFE2L2 pathway"`，`speciesName: "Homo sapiens"`，
`stIdVersion: R-HSA-9755511.5`。

用于：KEAP1 结合 NFE2L2、CUL3 参与的泛素化、NFE2L2 核转位、ARE 靶基因（HMOX1/NQO1）。
说明：本次只核对了通路条目的名称/物种/版本，未逐条抓取反应表；材料中的步骤描述来自该通路
的通行注释，属人工整理。

## 4. Gene Ontology（EBI QuickGO /ontology/go/terms）

| 标识符 | 返回 name | 用于 |
|---|---|---|
| GO:0005634 | nucleus | `CMP_NUCLEUS`（区室节点） |
| GO:0034599 | cellular response to oxidative stress | `MOL_ROS`（ROS/氧化应激） |

## 5. 没有核对/没有来源的内容（明确列出）

- 图中不包含任何表达量、显著性、置信度、时间点数值；材料也未给出，故未画、未标。
- 未使用 DOI 级文献引用；机制语句以 KEGG/Reactome/UniProt/GO 条目为来源。
- 未核对 SKI 与 SMAD2/3–SMAD4 复合物结合的具体结构证据（仅依据 UniProt P12755 的
  "Ski oncogene" 条目与 TGF-β 通路通行知识）；若评审需要，可补充原始文献。
