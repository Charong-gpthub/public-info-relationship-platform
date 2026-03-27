# 留痕与重算最小闭环交付记录 v0

统计日期：`2026-03-21`

## 1. 本轮目标

- 将工作台中的最小修改动作接入真实留痕。
- 在不引入复杂审批和批量流程的前提下，形成：
  - `PATCH -> ChangeSet`
  - `PATCH -> ReviewLog`
  - `PATCH -> needs_recompute`
  - `PATCH -> TaskRun`
- 让后台管理台真正能看到任务、变更集和审计日志。

## 2. 本轮实现

### 2.1 数据与迁移

- 新增迁移：
  - `20260321_0006_audit_and_recompute_min_loop`
- `seed_target` 新增字段：
  - `needs_recompute`
- 新增表：
  - `change_set`
  - `review_log`

### 2.2 工作台修改闭环

- `PATCH /api/workspace/seeds/{id}`
  - 记录变更集
  - 记录审计日志
  - 标记种子 `needs_recompute = true`
  - 生成 `recompute_object` 任务
- `PATCH /api/workspace/sources/{id}`
  - 记录变更集
  - 记录审计日志
  - 标记关联种子 `needs_recompute = true`
  - 生成 `recompute_object` 任务

### 2.3 后台管理台

- `GET /api/admin/tasks`
- `GET /api/admin/change-sets`
- `GET /api/admin/review-logs`

前端新增页面：

- `frontend/src/admin/TasksPage.tsx`
- `frontend/src/admin/ChangeSetsPage.tsx`
- `frontend/src/admin/ReviewLogsPage.tsx`

并更新路由：

- `/admin/tasks`
- `/admin/change-sets`
- `/admin/review-logs`

### 2.4 前台补充

- 种子页新增 `待重算` 列，直接显示 `needs_recompute`

## 3. 本轮边界

- 不做批量确认/批量驳回
- 不做任务执行器真实消费
- 不做重算完成回写
- 不做 `ReviewLog / ChangeSet` 编辑
- 不做复杂后台筛选与搜索

## 4. 关键文件

- `backend/migrations/versions/20260321_0006_audit_and_recompute_min_loop.py`
- `backend/models/entities.py`
- `backend/services/workspace.py`
- `backend/services/admin.py`
- `backend/api/admin.py`
- `backend/schemas/admin.py`
- `backend/schemas/workspace.py`
- `frontend/src/admin/TasksPage.tsx`
- `frontend/src/admin/ChangeSetsPage.tsx`
- `frontend/src/admin/ReviewLogsPage.tsx`
- `frontend/src/workspace/SeedsPage.tsx`
- `frontend/src/app/routes.tsx`
- `frontend/src/app/AppShell.tsx`

## 5. 验证结果

- `python -m unittest backend.tests.test_admin_audit_api backend.tests.test_app_skeleton` 通过
- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过
- `python scripts/init_app.py` 通过

补充说明：

- 默认数据库已升级到当前 migration head `20260321_0006`
- 前端构建仍有非阻塞 chunk size warning

## 6. 当前意义

- 这轮完成后，系统已经不只是“看得到数据”，而是开始具备最小后台治理能力。
- 现在已经有了可见的修改留痕、待重算标记和后台任务入口，MVP 从“演示级”继续往“可试用级”推进了一步。
