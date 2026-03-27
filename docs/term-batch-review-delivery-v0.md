# 标准项批量审核交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

把批量审核能力从 `relation_result` 扩展到 `standard_term`。

本轮完成的最小闭环是：

- 后台标准项审核页可筛选标准项
- 可批量把标准项标记为 `confirmed / rejected`
- 动作写入 `change_set + review_log`
- 标准项页能看到状态变化

## 2. 本轮范围

### 2.1 已完成

- `POST /api/admin/terms/batch-status`
- 后台标准项审核页
- 批量标记 `standard_term.status`
- 审计日志与变更集留痕

### 2.2 明确未做

- 标准项合并
- 标准项别名映射
- 批量改标准值
- 与事实重算联动
- 多对象联合批量审核

## 3. 关键实现

### 3.1 后端

- 新增接口：
  - `POST /api/admin/terms/batch-status`
- 批量动作：
  - 更新 `standard_term.status`
  - 创建 `change_set`
  - 为每条标准项写入 `review_log`

### 3.2 前端

- 新增后台页面：
  - `/admin/term-reviews`
- 支持按：
  - `sample_id`
  - `term_type`
  过滤
- 支持批量标记：
  - `confirmed`
  - `rejected`

## 4. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_batch_update_standard_terms_creates_change_set_and_review_logs`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

备注：

- 本轮没有新增 migration
- 前端构建仍有非阻塞的 chunk size warning

## 5. 结论

后台最小批量审核能力已经从关系结果扩展到了标准项。

当前后台已具备：

- 任务页
- 变更集页
- 审计日志页
- 关系审核页
- 标准项审核页

下一步最自然的延伸是：

- 把批量能力继续扩展到事实层
- 或推进第二轮正式来源补强
