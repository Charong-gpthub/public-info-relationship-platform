# 任务执行与重算完成回写交付记录 v0

日期：`2026-03-21`

## 本轮目标

- 让 `pending` 的 `recompute_object` 任务可以被真实执行
- 执行后回写任务状态
- 清除对应种子的 `needs_recompute`
- 同时提供后台页面动作和命令行入口

## 本轮实现

### 后端

- 扩展后台服务：
  - `backend/services/admin.py`
  - 新增 `run_pending_tasks()`
- 扩展后台接口：
  - `POST /api/admin/tasks/run-pending`
  - 文件：`backend/api/admin.py`
- 扩展 schema：
  - `backend/schemas/admin.py`
  - 新增 `TaskExecutionSummary`

### 前端

- 更新后台任务页：
  - `frontend/src/admin/TasksPage.tsx`
  - 新增“执行待处理任务”按钮
  - 执行成功后刷新任务列表并显示摘要

### 脚本

- 新增命令行入口：
  - `scripts/run_pending_tasks.py`
- 支持：
  - `--database`
  - `--limit`

## 当前执行规则

- 只执行 `status = pending` 的任务
- 当前仅支持：
  - `task_type = recompute_object`
- 当前仅处理：
  - `entity_type = seed_target`
- 执行成功后：
  - `task_run.status = completed`
  - `task_run.error_message = null`
  - `seed_target.needs_recompute = false`
- 执行失败后：
  - `task_run.status = failed`
  - `task_run.error_message` 写入失败原因

## 验证结果

- `python -m unittest backend.tests.test_admin_audit_api`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`
- `python scripts/run_pending_tasks.py --limit 10`

以上均通过。

## 边界说明

- 当前未实现真正的规则重算，仅实现最小完成回写闭环
- 当前未支持批量任务编排
- 当前未支持 capture / extract / build_relations / build_timeline 的真实执行
- 当前未提供任务失败重试策略
