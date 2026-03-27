# 抓取任务真实执行交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

把 `capture_source` 从“任务类型占位”推进到“真实可执行”。

本轮完成的最小闭环是：

- 在来源页把 `source_snapshot` 加入抓取队列
- 在后台任务页执行待处理任务
- 把远程 HTML 抓取到本地快照文件
- 回写 `source_snapshot` 的抓取结果字段
- 保留审计记录与任务记录

## 2. 本轮范围

### 2.1 已完成

- `POST /api/admin/sources/{source_id}/enqueue-capture`
- `capture_source` 任务真实执行
- 本地 HTML 快照写入
- `source_snapshot.status / captured_at / storage_path / content_hash` 回写
- 来源页“加入抓取队列”按钮
- 任务页执行待处理任务后的真实状态更新

### 2.2 明确未做

- PDF 抓取
- 附件下载
- 批量抓取编排
- 抓取失败重试策略增强
- 抽取器联动
- 抓取后自动进入 `extract_terms`

## 3. 关键实现

### 3.1 后端

- 新增来源入队接口：
  - `POST /api/admin/sources/{source_id}/enqueue-capture`
- `capture_source` 任务执行时：
  - 读取 `source_snapshot.source_url`
  - 下载远程 HTML
  - 写入本地文件
  - 计算 `sha256`
  - 更新 `source_snapshot`
- 入队动作会写入：
  - `change_set`
  - `review_log`
  - `task_run`

### 3.2 前端

- 来源页新增“加入抓取队列”按钮
- 入队成功后刷新：
  - 来源列表
  - 后台任务
  - 变更集
  - 审计日志

## 4. 当前形成的最小流程

1. 在来源页新建或查看某条来源记录
2. 点击“加入抓取队列”
3. 后台任务页执行待处理任务
4. 系统写入本地快照并回写来源状态

## 5. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_capture_source_and_run_pending_tasks_captures_snapshot`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`
- `python scripts/run_pending_tasks.py --limit 10`

备注：

- 前端构建仍有非阻塞的 chunk size warning

## 6. 结论

`capture_source` 已经从文档能力变成真实能力。

当前系统已具备：

- 明确的抓取入队入口
- 最小真实抓取执行
- 本地快照落盘
- 任务和审计留痕

下一步最自然的延伸是：

- `extract_terms` 最小真实接入
- 再把抓取结果进一步推进到标准项抽取链路
