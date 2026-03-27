# 页面与数据表映射 v0

## 1. 目标

本文件用于把页面字段清单、数据模型草案和时间模型真正连起来。  
目标是回答三个问题：

- 每个页面主要读哪些对象
- 每个页面主要写哪些对象
- 时间字段在页面上如何落位

## 2. 映射原则

- 页面只读写本页主任务相关对象
- 列表页优先读聚合视图或轻量查询结果
- 明细页优先读主对象 + 关联对象
- 时间字段必须明确区分：
  - 发布时间
  - 抓取时间
  - 生效时间
  - 事件发生时间
  - 系统记录时间

## 3. 前台研究工作台

### 3.1 项目首页

主要读取：

- `project`
- `seed_target`
- `source_snapshot`
- `standard_term`
- `tenure_fact`
- `relation_candidate`
- `change_set`

建议读法：

- 以项目为主键聚合统计
- 不直接在首页读取大量明细

时间字段：

- `当前时间切片` -> 页面状态字段 `as_of_date`
- `最近变更集` -> `change_set.created_at`
- `最近任务状态` -> 后续任务表的 `created_at / updated_at`

主要写入：

- 无主写入
- 仅写页面级查询状态，如 `as_of_date`

### 3.2 种子对象列表页

主要读取：

- `seed_target`
- `person`
- `organization`
- `source_snapshot` 聚合数
- `relation_result` 聚合数

时间字段：

- 无核心业务时间字段
- 可显示 `seed_target.updated_at`

主要写入：

- `seed_target`

### 3.3 来源查看页

主要读取：

- `source_snapshot`
- `seed_target`

时间字段映射：

| 页面字段 | 数据字段 |
| --- | --- |
| 抓取时间 | `source_snapshot.captured_at` |
| 发布时间 | `source_snapshot.published_at` |
| 来源更新时间 | `source_snapshot.source_updated_at` |
| 快照版本 | `source_snapshot.version_no` |

主要写入：

- `source_snapshot`

### 3.4 标准项确认页

主要读取：

- `standard_term`
- `source_snapshot`

时间字段：

- 一般不直接展示业务时间
- 可显示：
  - `standard_term.created_at`
  - `standard_term.updated_at`

主要写入：

- `standard_term`
- `review_log`
- `change_set`

### 3.5 事实抽取校正页

主要读取：

- `claim`
- `tenure_fact`
- `education_fact`
- `event_fact`
- `affiliation_fact`
- `source_snapshot`
- `person`
- `organization`
- `standard_term`

时间字段映射：

| 页面字段 | 主要数据字段 |
| --- | --- |
| 开始时间 | `start_date` |
| 结束时间 | `end_date` |
| 时间粒度 | `date_granularity` |
| 原始时间表达 | `time_text_raw` 或 `claim.asserted_time_text` |
| 来源发布时间 | `source_snapshot.published_at` |
| 抓取时间 | `source_snapshot.captured_at` |

主要写入：

- `tenure_fact`
- `education_fact`
- `event_fact`
- `affiliation_fact`
- `review_log`
- `change_set`

### 3.6 关系研究页

主要读取：

- `relation_candidate`
- `relation_result`
- `person`
- `organization`
- 关联事实对象

时间字段映射：

| 页面字段 | 主要数据字段 |
| --- | --- |
| 时间范围 | `effective_start_date` / `effective_end_date` |
| 时间切片 | 页面状态 `as_of_date` |
| 确认时间 | `relation_result.confirmed_at` |
| 失效时间 | `relation_result.invalidated_at` |

主要写入：

- `relation_candidate.status`
- `relation_result`
- `review_log`
- `change_set`

### 3.7 人物详情页

主要读取：

- `person`
- `tenure_fact`
- `education_fact`
- `event_fact`
- `relation_result`
- `timeline_event_result`
- `source_snapshot`

时间字段映射：

| 页面板块 | 主要数据字段 |
| --- | --- |
| 任职时间线 | `tenure_fact.start_date/end_date/date_granularity` |
| 教育轨迹 | `education_fact.start_date/end_date/date_granularity` |
| 公开事件 | `event_fact.event_date/event_end_date` |
| 派生时间线 | `timeline_event_result.event_date/event_class` |
| 当前时间切片 | 页面状态 `as_of_date` |

主要写入：

- 原则上不直接重写主数据
- 跳转事实校正和关系确认页后再写入

### 3.8 机构详情页

主要读取：

- `organization`
- `affiliation_fact`
- `relation_result`
- `source_snapshot`

时间字段映射：

| 页面板块 | 主要数据字段 |
| --- | --- |
| 历史变化摘要 | 机构相关事实或关系的 `start_date/end_date` |
| 关系时间范围 | `relation_result.effective_start_date/end_date` |
| 当前时间切片 | 页面状态 `as_of_date` |

主要写入：

- 无首期主写入

### 3.9 检索页

主要读取：

- `person`
- `organization`
- `relation_result`
- `timeline_event_result`
- 后续全文检索视图

时间字段映射：

| 页面字段 | 说明 |
| --- | --- |
| 时间范围 | 过滤 `start_date/end_date/event_date` |
| 时间切片 | `as_of_date` |

主要写入：

- 无主写入
- 仅写页面级查询条件

## 4. 后台管理台

### 4.1 任务管理页

主要读取：

- 首期建议后续新增 `task_run` 表

时间字段：

- `created_at`
- `updated_at`
- `started_at`
- `finished_at`

### 4.2 标准项库管理页

主要读取：

- `standard_term`
- `source_snapshot`

主要写入：

- `standard_term`
- `review_log`
- `change_set`

### 4.3 批量修改与变更集页

主要读取：

- `change_set`
- `review_log`

时间字段：

- `change_set.created_at`
- `change_set.updated_at`

主要写入：

- `change_set`
- `review_log`

### 4.4 规则管理页

首期建议：

- 先读取规则文档配置
- 后续再落规则表

### 4.5 索引与重算页

主要读取：

- `tenure_fact.needs_recompute`
- `education_fact.needs_recompute`
- `event_fact.needs_recompute`
- `relation_candidate.needs_recompute`
- `relation_result.needs_recompute`
- `timeline_event_result.needs_recompute`

时间字段：

- 影响时间区间来自被修改对象自身的时间字段

### 4.6 日志与健康页

首期建议：

- 先基于应用日志和任务日志
- 后续再落独立日志表

## 5. 页面级时间查询标准

首期统一建议：

- 列表页支持 `time_range_start` / `time_range_end`
- 关系页、人物页、机构页支持 `as_of_date`
- 时间线页或时间线区块支持按事件时间排序

## 6. 当前实现前还需补的映射

- 页面字段到 API DTO 的映射
- API DTO 到数据库对象的映射
- 任务页和日志页的最小表结构

## 7. 结论

页面与数据表映射的核心不是简单列出“哪个字段读哪个表”，而是统一三件事：

- 页面主任务
- 主读写对象
- 时间字段的落位方式

这三件事统一后，后续起前后端骨架才不容易返工。
