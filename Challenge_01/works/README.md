# works/ — V3 演示作品（合成夹具，非平台正式案例）

本目录的全部图稿都由 `skill/scripts/` 中的脚本在 2026-12-09 重新运行生成，
**没有复制或改名 V2 的任何图稿**。输入材料是依据教科书通路自编的教学样例，
不是文献原文，也不是组织方的隐藏案例；`works/` 的产物不进入 `skill/` 上传包。

## 目录结构

```
works/
  run_works.py                 # 真实重跑脚本（verify→render→validate→assemble）
  works_manifest.json          # 每案例的退出码、spec_sha256、产物 SHA-256、布局指标
  case_<name>/
    input/case.json            # 本地输入契约（case_id / task / materials / output_contract）
    input/material.txt         # 来源材料原文
    input/spec.json            # 抽取结果（实体、关系、source）
    input/env_probe.json       # 字体/平台工具探测；本地 renderer_available=false
    output/figure.svg|png|pdf  # 渲染器真实产物
    output/provenance.json     # spec_sha256 + 每个实体/关系的 source
    output/preflight.json      # 机械预检结果
    output/source_check.json   # 来源锚定结果
    output/result.json         # assemble_result.py 生成
    run.log                    # 四步命令、退出码、stdout/stderr
  edit_demo/
    material.txt
    before/spec.json + output/ # 编辑前（直接 PER2 ⊣ CLOCK/BMAL1）
    after/spec.json  + output/ # 编辑后（插入 PER2–CRY1 复合物与核转位）
    change_record.json         # 前后 spec_sha256、增删实体/关系、理由
```

## 跑法

```bash
python works/run_works.py
```

脚本会先删除每案例 `output/` 中的 7 个交付物，再重新执行四步管线，因此重复运行
不会复用旧文件。退出码 0 表示所有预期退出码与 `status` 均成立。

## 案例与结果（2026-12-09 实测）

| 案例 | 内容 | 实体/关系 | verify | render | validate | assemble | status | spec_sha256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| case_autophagy | 营养应激下的自噬起始（mTORC1/AMPK→ULK1→VPS34→PI3P→WIPI2→LC3-II） | 7/6 | 0 | 0 | 0 | 0 | complete | `489d980f…e9cefd0a` |
| case_circadian | 昼夜节律负反馈环（CLOCK/BMAL1→PER2/CRY1→PER2–CRY1⊣CLOCK/BMAL1） | 5/6 | 0 | 0 | 0 | 0 | complete | `c4472749…4c94f33a` |
| case_er_stress | 内质网应激 UPR 三分支（PERK/ATF6/IRE1） | 9/9 | 0 | 0 | 0 | 0 | complete | `b5668b5e…80286f73` |
| case_negative_unsourced | 负例：`enzyme_y.source = UNSPECIFIED` | 3/2 | 1 | 0 | 1 | 0 | partial | `93bcf22f…457cfa3a` |

每个正向案例的 `preflight.json.all_pass=true`、`source_check.json.all_anchored=true`；
负例 `preflight` 的 `no UNSPECIFIED entity source` 为 false，`result.json` 带 `limits`。
三个正向案例的 `spec_sha256` 与 V2 的 6 个夹具（`f69a357c…`、`37837aa4…`、
`7b378422…`、`cc40c1ee…`、`7b0b2e9c…`、`03a7b007…`）均不相同。

## 编辑演示（source-preserving edit）

- 编辑前：`clock→per2 activates`、`clock→cry1 activates`、`per2→clock inhibits`
  （把抑制归给 PER2 单体）。
- 编辑后：新增 `PER2–CRY1` 复合物与 `细胞核`，把抑制改由
  `per_cry→clock inhibits` 承担，并加 `per_cry→nucleus translocates`；
  删除了 `per2→clock inhibits`。
- 两版都由同一 `render_schematic.py` 重绘，`before/after` 均 `complete`；
  `change_record.json` 记录 `spec_sha256` 从 `fbc32bd5…` 变为 `fcb66114…`。
- 所有新增 source 都能在 `edit_demo/material.txt` 原文中找到。

## 已知缺陷（实测，不隐瞒）

1. **有环图边缘裁切**：`case_circadian` 的 spring 布局把 `clock` 放在 y=0.12 in、
   `cry1` 放在 x=0.12 in、`nucleus` 放在 x=7.88/y=5.88 in，而节点框半宽/半高
   约 0.2–0.9 in，导致 3 个节点框被画布边缘裁切；图例（y=0.12 in）也可能与
   `clock` 重叠。`works_manifest.json` 的 `layout.boxes_out_of_canvas` 记录了这三个 id。
   分层布局的案例（autophagy、er_stress、negative）没有被裁切的节点。
2. **箭头端点被节点框遮住**：关系线在距目标中心 0.34 in 处截断，节点框半宽
   常大于该值，因此部分箭头/抑制端点被节点框覆盖；线色与线型仍能区分关系语义，
   方向需结合 `provenance.json` 核对。
3. **平台预览未生成**：本地没有 `pdf-render-tool` / `office-renderer`，
   `renderer_available=false`；`figure.png` 是 matplotlib 直接导出，不是平台预览。

这些缺陷来自共享渲染器本身（V3 要求脚本逐字节复制，未改动），已在
`quality_assessment.md` 中作为"缺证据/限制"记录。

## 复现环境

Windows 10 x64、Python 3.11.9、matplotlib 3.8.2、networkx 3.4.2、numpy 1.26.x；
可用 CJK 字体：Microsoft YaHei、SimHei、Noto Sans SC、Noto Serif SC、DengXian、
FangSong、KaiTi。渲染 stderr 无缺字警告。
