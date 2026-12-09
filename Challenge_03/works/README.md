# works/ — V3 运行产物（新夹具）

本目录由 `tests/run_tests.py` 真实运行生成（2026-12-09，Python 3.11.9 / matplotlib 3.8.2 /
networkx 3.4.2），不是手工放置的预制答案。每个案例目录含：

```
spec.json              输入（实体/关系/图例/导出参数）
source_material.txt    输入材料（每条事实带来源）
run.log                四条命令与退出码、spec sha256、锚定统计
source_check.json      verify_sources.py 产出（逐元素锚定）
figure.svg             可编辑源文件（文字为 <text>）
figure.png             300 DPI 位图（含 pHYs）
figure.pdf             矢量 PDF（%PDF + %%EOF）
provenance.json        render_schematic.py 产出（实体/关系来源 + spec_sha256 + layout）
preflight.json         validate_outputs.py 产出（10 项机械检查）
result.json            assemble_result.py 产出（status 由前两者决定）
```

## 案例

| 目录 | 类型 | 实体/关系 | 结构 | 状态 |
|---|---|---:|---|---|
| `case_tgfb_smad/` | 正向 | 7 / 6 | TGF-β→TGFBR2→TGFBR1→SMAD2/3→SMAD4→SNAI1，SKI⊣SMAD2/3 | complete |
| `case_jak_stat_feedback/` | 正向 | 5 / 5 | IFNG→IFNGR1→JAK1→STAT1→SOCS1⊣JAK1（负反馈环） | complete |
| `case_nrf2_keap1/` | 正向 | 7 / 6 | ROS⊣KEAP1⊣(binds)NFE2L2；CUL3 泛素化 NFE2L2；核转位；ARE 靶基因 | complete |
| `case_reject_missing_entity/` | 负例 | 2 / 2（其中 1 条引用缺失实体） | `relationships[0].from="PROT_CUL3"` 未定义 | partial（故意拒绝） |

## 负例说明（case_reject_missing_entity）

该案例**没有** `figure.svg/png/pdf`，因为 `render_schematic.py` 在写文件前就拒绝执行：

- `source_check.json`：`all_anchored=true`（来源字符串本身可在材料中锚定）；
- `preflight.json`：`all_pass=false`（4 个文件项 + SVG 文本 + PNG/PDF 完整性全部失败）；
- `result.json`：`status="partial"`，`limits` 写明 `all_pass=false`；
- `run.log`：第 2 步 `render_mechanism.py` 退出码 2，stderr 为
  `relationship references unknown entity id: 'PROT_CUL3'`。

这是"失败也要留下可复核证据"的示例：错误案例同样保留输入、来源检查、preflight 与
组装后的状态，而不是静默丢图。

## 已知限制（与图面相关，如实记录）

1. **区室是扁平图**：`case_nrf2_keap1` 用独立 `细胞核（区室）` 节点 + `transports` 边表达
   入核，没有容器嵌套、没有核膜/细胞膜图元。
2. **布局是固定网格/spring**：DAG 按最长链分层（x 间距由画布宽度决定）；有环图用
   `networkx.spring_layout(seed=42)` 后做节点感知边距。节点顺序会影响 spring 结果，本目录
   的实体顺序已用 `tests/run_tests.py::layout_metrics()` 检查过「边穿过无关节点 = 0」。
3. **图例只覆盖关系类型**：节点填充/描边编码实体类别（`KIND_COLOR/KIND_EDGE`），但共享
   渲染器不生成类别图例；类别编码以 `SKILL.md`「视觉语法」的表格为准。
4. **数值编码未使用**：本批夹具不含表达量/显著性数值，图上也没有数值标注；若输入给出数值，
   需先确认其能在材料中锚定（`verify_sources.py --strict-numbers`）。
5. **来源核对范围**：UniProt/KEGG/Reactome/GO 条目的 ID 与名称已联网核对（见
   `SOURCE_VERIFICATION.md`），但机制语句的因果方向仍由作者按通路注释整理，属人工判断，
   不是数据库逐条引用。
