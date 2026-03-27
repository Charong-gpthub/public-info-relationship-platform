# 标准项抽取任务真实接入交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

把 `extract_terms` 从任务类型占位推进到最小真实能力。

本轮完成的最小闭环是：

- 已抓取来源可加入标准项抽取队列
- 后台任务页执行待处理任务
- 系统从已抓取 HTML 中提取 `<title>`
- 将结果写入 `standard_term`
- 在标准项页可直接看到抽取结果

## 2. 本轮范围

### 2.1 已完成

- `POST /api/admin/sources/{source_id}/enqueue-extract-terms`
- `extract_terms` 任务真实执行
- 从本地 HTML 快照中提取 `<title>`
- 以 `term_type=page_title` 写入 `standard_term`
- 来源页“加入标准项抽取队列”按钮

### 2.2 明确未做

- 机构名抽取
- 职务名抽取
- 人名抽取
- 多字段标准项映射
- 抽取后自动进入事实抽取
- 抽取结果人工确认页

## 3. 关键实现

### 3.1 后端

- 新增来源入队接口：
  - `POST /api/admin/sources/{source_id}/enqueue-extract-terms`
- `extract_terms` 任务执行时：
  - 读取本地抓取文件
  - 提取 HTML `<title>`
  - 以稳定 `external_key` 幂等写入 `standard_term`
  - 将 `source_snapshot.status` 更新为 `terms_extracted`
- 入队动作会写入：
  - `change_set`
  - `review_log`
  - `task_run`

### 3.2 前端

- 来源页新增“加入标准项抽取队列”按钮
- 入队成功后刷新：
  - 来源列表
  - 标准项列表
  - 后台任务
  - 变更集
  - 审计日志

## 4. 当前形成的最小流程

1. 在来源页加入抓取队列
2. 后台任务页执行待处理任务
3. 来源写入本地 HTML 快照
4. 在来源页加入标准项抽取队列
5. 后台任务页再次执行待处理任务
6. 标准项页看到 `page_title` 抽取结果

## 5. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_terms_and_run_pending_tasks_creates_page_title_term`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`
- `python scripts/run_pending_tasks.py --limit 10`

备注：

- 本轮没有新增 migration
- 前端构建仍有非阻塞的 chunk size warning

## 6. 结论

`extract_terms` 已经从占位能力变成真实能力。

当前系统已具备：

- 抓取入队
- 真实抓取执行
- 抽取入队
- 最小标准项抽取执行
- 标准项落库与前台可见

下一步最自然的延伸是：

- `extract_facts` 最小真实接入
- 把标题抽取进一步推进到任职事实生成链路
