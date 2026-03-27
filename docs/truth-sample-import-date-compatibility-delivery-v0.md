# 真值样本导入日期兼容修复交付 v0

统计日期：`2026-03-23`

## 本轮目标

- 修复真值样本来源包中“栏目页，无明确发布时间”这类非 ISO 文本导致的导入回归失败。
- 保持样本来源补强文档可读性，同时不阻塞样本导入和联调。

## 本轮改动

- `scripts/import_truth_samples.py`
  - `parse_iso_datetime()` 现在对非 ISO 文本安全回退为 `None`。
- `backend/tests/test_import_truth_samples.py`
  - 新增对 `ZJ-M-01` 样本中 `S5` 来源无发布时间时落库为 `None` 的断言。
  - 将来源数量断言改为依据当前 `sources.md` 动态计算，避免后续来源补强反复打碎测试。
- `backend/tests/test_workspace_person_api.py`
  - 将人物接口中的来源数量断言改为依据当前样本包动态计算。

## 结果

- 真值样本导入重新恢复稳定。
- 第二轮官方来源补强后的样本包可以继续直接进入导入和人物页聚合链路。
- 后续来源包允许保留“无明确发布时间”这类栏目页描述，不再要求强行伪造日期。

## 验证

- `python -m unittest backend.tests.test_import_truth_samples`
- `python -m unittest backend.tests.test_workspace_person_api.WorkspacePersonApiTestCase.test_person_endpoint_returns_seed_person_sources_and_terms`
- `python -m unittest discover -s backend/tests -p "test_*.py"`

## 当前结论

- 来源元数据的“可读描述”和数据库里的“可解析时间”已经解耦。
- 该问题已不再阻塞样本导入、人物页聚合和后续回归测试。
