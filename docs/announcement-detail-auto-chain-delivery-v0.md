# 公告详情页自动抓取与抽取联动交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

在已有两段能力基础上，把第三段真正串起来：

- 任免公告列表页可拆出公告详情页子来源
- 子来源可自动进入抓取队列
- 子来源抓取完成后可自动进入标准项抽取和事实抽取队列

目标是补上：

- `列表页 -> 详情页 -> 抓取 -> 抽取`

这条最小自动联动链路。

## 2. 本轮实现

### 后端

- 在 `backend/services/admin.py` 中新增最小任务去重助手：
  - `_source_task_already_exists`
  - `_enqueue_source_task_if_missing`
- 扩展列表页展开任务：
  - `_execute_expand_announcement_list_task`
  - 创建子 `source_snapshot` 后，自动为子详情页挂 `capture_source`
- 扩展抓取任务：
  - `_execute_capture_source_task`
  - 当抓取对象是列表页拆出的详情页时，自动挂：
    - `extract_terms`
    - `extract_facts`

### 测试

- 新增链路测试：
  - `test_expand_announcement_list_auto_chains_child_capture_and_fact_extraction`
- 调整现有幂等测试口径：
  - 保证子来源不重复创建
  - 保证自动跟进任务不重复扩张

## 3. 当前支持范围

- 列表页来源：
  - 官方任免公告列表页模板
- 子详情页来源：
  - 由列表页展开生成的子 `source_snapshot`
- 自动联动任务：
  - `capture_source`
  - `extract_terms`
  - `extract_facts`

## 4. 明确未做

- 不自动生成关系结果
- 不自动生成时间线结果
- 不引入新的任务类型
- 不做公告详情页批量回滚
- 不做多模板统一抽象层

## 5. 验证结果

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_expand_announcement_list_auto_chains_child_capture_and_fact_extraction`
- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_expand_announcement_list_creates_child_sources_idempotently`
- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_capture_source_and_run_pending_tasks_captures_snapshot`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

备注：

- 前端构建仍有非阻塞 chunk size warning

## 6. 结论

这一步完成后，“官方半集中列表源”这条路线已经不只是：

- 能拆列表

也已经变成：

- 能拆列表
- 能自动抓详情
- 能自动进入最小抽取链路

这让任免公告类来源第一次真正形成了端到端的自动化主干。
