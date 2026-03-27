# 事实层批量审核交付说明 v0

统计日期：`2026-03-22`

## 本轮目标

- 为 `tenure_fact` 引入最小状态字段
- 打通后台事实批量改状态接口
- 提供后台事实审核页
- 让事实列表真实展示状态
- 保持动作进入 `change_set + review_log`

## 本轮实现

### 1. 数据层

- 新增迁移：`20260322_0008_tenure_fact_status_review`
- `tenure_fact` 新增 `status`
- 样本导入的任职事实默认写为 `candidate`
- 标题模式自动抽取的任职事实默认写为 `extracted`

### 2. 后端接口

- 新增 `POST /api/admin/facts/batch-status`
- 支持批量将 `tenure_fact` 标记为：
  - `confirmed`
  - `rejected`
- 自动写入：
  - `change_set`
  - `review_log`

### 3. 前端页面

- 新增后台事实审核页：`/admin/fact-reviews`
- 支持：
  - 按 `sample_id`
  - 按 `person_name`
  - 按 `organization_name`
  查询事实
- 支持批量标记：
  - `confirmed`
  - `rejected`

### 4. 只读展示增强

- 事实页新增 `状态` 列
- 事实审核页直接复用任职事实只读链路

## 关键文件

- `backend/migrations/versions/20260322_0008_tenure_fact_status_review.py`
- `backend/models/entities.py`
- `backend/api/admin.py`
- `backend/schemas/admin.py`
- `backend/services/admin.py`
- `backend/services/workspace.py`
- `backend/schemas/workspace.py`
- `scripts/import_truth_samples.py`
- `frontend/src/admin/FactReviewPage.tsx`
- `frontend/src/app/routes.tsx`
- `frontend/src/app/AppShell.tsx`
- `frontend/src/workspace/FactsPage.tsx`
- `frontend/src/lib/api.ts`
- `frontend/src/types/workspace.ts`
- `backend/tests/test_admin_audit_api.py`
- `backend/tests/test_init_app.py`

## 验证结果

- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过
- `python scripts/init_app.py` 可执行
- `python scripts/import_truth_samples.py --sample-id ZJ-M-01 --sample-id ZJ-M-02` 可执行

## 当前边界

- 只支持 `tenure_fact` 的批量改状态
- 还没有事实层批量编辑字段
- 还没有事实层批量驳回后的自动回流逻辑
- 还没有正文级 Claim 证据模型

## 结果

- 后台批量审核能力已从：
  - `relation_result`
  - `standard_term`
  扩展到：
  - `tenure_fact`

- 事实层现在已经具备：
  - 状态
  - 批量审核
  - 留痕
  - 前台可见
