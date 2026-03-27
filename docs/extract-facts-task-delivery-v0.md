# 事实抽取任务真实接入交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

把 `extract_facts` 从任务类型占位推进到最小真实能力。

本轮完成的最小闭环是：

- 已抓取来源可加入事实抽取队列
- 已抽取标题可继续进入事实抽取
- 系统从标题模式中抽出一条最小任职事实
- 将结果写入 `tenure_fact`
- 在事实页可直接看到抽取结果

## 2. 本轮范围

### 2.1 已完成

- `POST /api/admin/sources/{source_id}/enqueue-extract-facts`
- `extract_facts` 任务真实执行
- 基于标题模式 `某人任某机构某职务` 生成一条最小任职事实
- 自动补建最小 `person / organization / position term`
- 来源页“加入事实抽取队列”按钮

### 2.2 明确未做

- 多条事实抽取
- 正文段落抽取
- 时间字段抽取
- 教育事实抽取
- 事件事实抽取
- 事实确认/编辑工作流

## 3. 关键实现

### 3.1 后端

- 新增来源入队接口：
  - `POST /api/admin/sources/{source_id}/enqueue-extract-facts`
- `extract_facts` 任务执行时：
  - 优先读取已抽取 `page_title`
  - 回退到抓取 HTML `<title>`
  - 用最小标题模式抽出：
    - `person`
    - `organization`
    - `position`
  - 幂等写入：
    - `person`
    - `organization`
    - `standard_term(position)`
    - `tenure_fact`
  - 将 `source_snapshot.status` 更新为 `facts_extracted`

### 3.2 前端

- 来源页新增“加入事实抽取队列”按钮
- 按当前轻量流程要求，按钮只在 `terms_extracted` 后可用

## 4. 当前形成的最小流程

1. 在来源页加入抓取队列
2. 后台任务页执行抓取
3. 在来源页加入标准项抽取队列
4. 后台任务页执行标准项抽取
5. 在来源页加入事实抽取队列
6. 后台任务页执行事实抽取
7. 事实页看到任职事实

## 5. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_facts_and_run_pending_tasks_creates_tenure_fact`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`
- `python scripts/run_pending_tasks.py --limit 10`

备注：

- 本轮没有新增 migration
- 前端构建仍有非阻塞的 chunk size warning

## 6. 结论

`extract_facts` 已经从占位能力变成最小真实能力。

当前系统已经具备真实三段链路：

- `capture_source`
- `extract_terms`
- `extract_facts`

下一步最自然的延伸是：

- 把批量审核/批量修改扩展到标准项
- 或把事实抽取从标题模式扩展到正文模式
