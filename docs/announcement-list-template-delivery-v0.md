# 官方任免公告列表页集中抓取模板交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

把“集中来源策略”中的第二条主线接进系统：

- `官方任免公告 / 公报 / 通知列表页`

本轮完成的是最小可用模板：

- 已抓取的任免公告列表页可加入解析队列
- 系统会从列表页中筛出任命 / 任职 / 任免 / 通知类链接
- 自动生成新的 `source_snapshot`
- 生成的子来源进入 `pending_capture`

## 2. 本轮范围

### 2.1 已完成

- 新增任免列表解析任务入队接口
- 新增 `expand_announcement_list` 任务执行
- 支持从列表页 HTML 中提取公告类链接
- 支持相对链接转绝对链接
- 支持幂等重跑，不重复创建子来源
- 来源页新增“加入任免列表解析队列”按钮

### 2.2 明确未做

- 不直接抓取列表页拆出来的公告详情页
- 不直接从公告详情页抽取事实
- 不做列表翻页抓取
- 不做发布时间抽取
- 不做复杂栏目模板配置

## 3. 当前模板口径

当前首版模板处理的是：

- 已抓取的官方公告列表页
- 页面中存在 `<a href=\"...\">标题</a>` 链接
- 标题中命中：
  - `任免`
  - `任命`
  - `任职`
  - `免职`
  - `免去`
  - `通知`

符合条件的链接会被视为公告子来源，并写入 `source_snapshot`。

## 4. 关键实现

### 4.1 后端

- 新增：
  - `POST /api/admin/sources/{source_id}/enqueue-expand-announcement-list`
- 新增任务类型：
  - `expand_announcement_list`
- 列表页解析后，会为每条公告链接写入：
  - `seed_target_id`
  - `sample_id`
  - `external_key`
  - `source_url`
  - `status=pending_capture`

### 4.2 前端

- 来源页新增：
  - `加入任免列表解析队列`
- 当前按钮与现有抓取 / 标准项抽取 / 事实抽取按钮并列

## 5. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_expand_announcement_list_creates_child_sources_idempotently`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

备注：

- 前端构建仍有非阻塞 chunk size warning
- 当前不影响交付

## 6. 结论

“官方半集中列表源”这条路线现在已经不是纯策略，而是形成了两条真实模板能力：

- `官方领导页 / 班子页` 模板
- `官方任免公告列表页` 模板

下一步最自然的延伸是：

- 把列表页拆出来的公告详情页接入自动抓取
- 把公告详情页事实抽取增强到任命 / 免职事件级别
