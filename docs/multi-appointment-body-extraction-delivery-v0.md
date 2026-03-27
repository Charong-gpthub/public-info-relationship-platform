# 多任命公告正文抽取交付 v0

统计日期：`2026-03-23`

## 本轮目标

- 让 `extract_facts` 不再只从一份任命公告正文里抽取一条 `tenure_fact`。
- 支持从同一公告正文中的多条任命语句抽出多条最小任职事实。

## 本轮改动

- `backend/services/admin.py`
  - 新增 `_extract_body_tenures()`，支持从正文抽取多条任命事实。
  - `_extract_body_tenure()` 保留为单条包装，兼容既有逻辑。
  - `_execute_extract_facts_task()` 现已支持一条来源写入多条 `tenure_fact`。
  - 多条事实时，`external_key` 自动追加 `:001 / :002 ...` 后缀，保持幂等。
  - 调整正文匹配里的职位顺序，优先匹配更长职位名，例如 `常务副省长` 优先于 `副省长`。
- `backend/tests/test_admin_audit_api.py`
  - 新增多任命公告正文抽取测试。

## 支持的最小场景

- `经研究，决定任命刘捷为浙江省人民政府省长。`
- `经研究，决定任命徐文光为浙江省人民政府常务副省长。`

同一正文出现多条类似语句时，可以一次生成多条 `tenure_fact`。

## 验证

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_facts_creates_multiple_tenure_facts_from_multi_notice_body`
- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_facts_creates_tenure_fact_from_appointment_notice_body`
- `python -m unittest discover -s backend/tests -p "test_*.py"`

## 当前结论

- 正文级事实抽取已经从“单条任命”迈到“多条任命”。
- 这让任免公告详情页自动抓取链路更接近真实批量人事通知场景。
