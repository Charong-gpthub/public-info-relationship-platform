# 最小自动时间线结果生成交付 v0

统计日期：`2026-03-23`

## 本轮目标

- 让系统不再只依赖真值样本预置的 `timeline_event_result`。
- 在真实抽取出任职事实后，自动生成最小时间线结果。

## 本轮改动

- `backend/services/admin.py`
  - `extract_facts` 完成后会自动挂入一个 `build_timeline` 任务。
  - 新增 `_execute_build_timeline_task()`。
  - 当前最小自动规则：
    - 读取同一来源抽出的 `tenure_fact`
    - 为每条任职事实生成一条 `timeline_event_result`
    - `event_type = role_observed`
    - `event_date = tenure_fact.start_date`
    - 默认状态为 `candidate`
  - 结果使用稳定 `external_key`，支持幂等更新。
- `backend/tests/test_admin_audit_api.py`
  - 新增自动时间线结果生成测试。

## 当前边界

- 仅支持最小 `role_observed`
- 仅基于已抽取的 `tenure_fact`
- 不涉及升迁、平调、降职等派生事件
- 不涉及复杂时间线合并与冲突处理

## 验证

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_extract_facts_auto_enqueues_build_timeline_and_generates_timeline_result`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

## 当前结论

- 系统已经具备“从事实自己长出最小时间线结果”的能力。
- 至此，MVP 所需的事实、关系、时间线三条主链都已具备自动生成起点。
