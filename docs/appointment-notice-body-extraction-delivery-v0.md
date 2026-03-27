# 任命公告正文抽取增强交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

在现有标题模式和通用正文回退之外，补上官方任命公告最常见的一类正文表达：

- `决定任命某人为某机构某职务`

本轮目标是让公告详情页在不依赖标题模式的情况下，也能直接产出最小任职事实。

## 2. 本轮范围

### 2.1 已完成

- 新增任命公告正文模式
- 支持从正文句式中提取：
  - 人名
  - 机构名
  - 职务名
- 生成最小 `tenure_fact`

### 2.2 明确未做

- 免职 / 免去事件单独建模
- 多条任命同页抽取
- 正文段落级多模式组合
- 任命公告的时间字段精确推断

## 3. 当前支持的正文模式

当前新增支持：

- `决定任命刘捷为浙江省人民政府省长`

抽取结果会写入：

- `person`
- `organization`
- `position`
- `time_text_raw`

当前时间粒度仍保守为：

- `unknown`

## 4. 关键实现

- 在正文抽取逻辑中，优先匹配任命公告模式
- 避免被通用 `某人任某职` 模式误判
- 仍然沿用现有 `extract_facts` 任务链路，不新增任务类型

## 5. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_facts_creates_tenure_fact_from_appointment_notice_body`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

备注：

- 前端构建仍有非阻塞 chunk size warning

## 6. 结论

正文抽取现在已经不只会处理：

- 标题模式
- 通用正文 `某人任某职` 模式

也已经开始支持：

- `任命公告正文` 模式

这一步让“任免公告列表页 -> 公告详情页 -> 任职事实”这条链路更接近实际可用。
