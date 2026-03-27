# 最小自动关系生成交付 v0

统计日期：`2026-03-23`

## 本轮目标

- 让系统不再只依赖真值样本预置的 `relation_result`。
- 在真实抽取出多条任职事实后，自动生成最小人际关系结果。

## 本轮改动

- `backend/services/admin.py`
  - `extract_facts` 完成后会自动挂入一个 `build_relations` 任务。
  - 新增 `_execute_build_relations_task()`。
  - 当前最小自动规则：
    - 同一来源中抽出的多条 `tenure_fact`
    - 若人物不同且机构相同
    - 自动生成一条 `same_leadership_team` 类型的 `relation_result`
    - 默认状态为 `candidate`
  - 关系结果使用稳定 `external_key`，支持重复执行时幂等更新。
- `backend/tests/test_admin_audit_api.py`
  - 新增自动关系生成测试：
    - `extract_facts`
    - 自动挂起 `build_relations`
    - 执行后得到一条 `same_leadership_team`

## 当前边界

- 仅支持最小 `same_leadership_team`
- 仅基于同一来源抽出的任职事实
- 不涉及候选关系工作流
- 不涉及复杂时间重叠判断
- 不涉及 `formal_hierarchy / working_proximity` 自动生成

## 验证

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_extract_facts_auto_enqueues_build_relations_and_generates_same_team_result`
- `python -m unittest discover -s backend/tests -p "test_*.py"`

## 当前结论

- 系统已经具备“从事实自己长出最小关系结果”的能力。
- 这标志着关系层开始从“纯样本驱动”进入“抽取驱动 + 样本校验”的阶段。
