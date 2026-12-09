# works/ — V3 真实案例产物（非预制答案）

本目录由 `python tests/build_works.py` 用 `skill/scripts/` 真实生成；每个案例的 `result.json` 均由 `assemble_result.py` 读取实际 `preflight.json` 后组装。

| 案例 | 类型 | 状态 | 实体/关系 | 说明 |
|---|---|---|---|---|
| membrane_apparatus | 正向：膜分离装置 | complete | 5/4 | 进料 + 渗透/截留双出口 |
| photocatalysis_apparatus | 正向：光催化装置 | complete | 5/3 | 光照/冷却/取样三接口 |
| photocatalysis_route | 正向：技术路线 | complete | 8/7 | ①–⑥ 六步 + M1/M2 |
| membrane_bad_ref | 负例：关系引用缺失部件 | partial | 3/2 | render rc=2，无 figure.*（不伪造） |
| filtration_truncated | 负例：PDF 截断 | partial | 4/3 | 7 个文件齐全，但 preflight 拦截 `%%EOF` 缺失 |

复跑：`python tests/build_works.py`；验收：`python tests/run_tests.py`。
