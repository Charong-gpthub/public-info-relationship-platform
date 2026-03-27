# 时间线结果层只读链路交付记录 v0

日期：`2026-03-21`

## 本轮目标

- 把样本中的时间线结果导入 `timeline_event_result`
- 提供最小只读接口
- 在人物页和独立列表页中展示时间线结果
- 保持只读，不引入派生事件和编辑能力

## 本轮实现

### 后端

- 新增迁移：
  - `backend/migrations/versions/20260321_0007_timeline_result_read_model.py`
- 扩展模型：
  - `backend/models/entities.py`
  - `TimelineEventResult` 增加：
    - `sample_id`
    - `external_key`
    - `organization_id`
    - `title_term_id`
- 扩展样本导入：
  - `scripts/import_truth_samples.py`
  - 从 `expected-timeline.json -> timeline_snapshots[*].active_roles`
    导入 `active_role_snapshot`
- 新增只读能力：
  - `GET /api/workspace/timeline-results`
  - `GET /api/workspace/persons/{seed_id}` 返回 `timeline_results`

### 前端

- 新增页面：
  - `frontend/src/workspace/TimelineResultsPage.tsx`
- 更新人物页：
  - `frontend/src/workspace/PersonPage.tsx`
  - 新增“时间线结果”区块
- 更新导航与路由：
  - `frontend/src/app/routes.tsx`
  - `frontend/src/app/AppShell.tsx`

## 当前支持范围

- 事件类型：
  - `active_role_snapshot`
- 主体类型：
  - `person`
- 数据来源：
  - 真值样本 `expected-timeline.json`
- 当前展示字段：
  - 人物
  - 机构
  - 职务
  - 事件类型
  - 事件日期
  - 状态

## 验证结果

- `python -m unittest backend.tests.test_import_truth_samples`
- `python -m unittest backend.tests.test_workspace_read_api`
- `python -m unittest backend.tests.test_workspace_person_api`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

以上均通过。

## 边界说明

- 未引入 `timeline_event_result` 编辑能力
- 未引入派生事件
- 未引入图形时间轴
- 未引入事件来源的独立证据链
