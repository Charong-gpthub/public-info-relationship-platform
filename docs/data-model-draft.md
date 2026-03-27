# 数据模型草案

## 1. 目标

本草案用于把当前架构设计进一步压实到“表级对象 + 关键字段 + 关系约束”层面，便于后续选型和落表。

时间补充原则：

- 时间是一等概念
- 详细时间模型见 `docs/time-model-and-temporal-rules.md`

首期原则：

- 先压实主链路
- 先满足标准化、留痕和可重算
- 先支持少量种子对象与核心页面
- 不为未来扩展过度设计

## 2. 分层与主对象

### 2.1 项目与入口层

#### `project`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `name` | 项目名称 |
| `code` | 项目标识 |
| `status` | 项目状态 |
| `description` | 描述 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `seed_target`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `project_id` | 所属项目 |
| `seed_type` | `person` / `organization` |
| `display_name` | 展示名 |
| `priority` | 优先级 |
| `level_hint` | 层级提示 |
| `domain_profile` | 研究域 |
| `expand_depth_limit` | 扩展深度上限 |
| `status` | 种子状态 |
| `notes` | 备注 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

### 2.2 原始快照层

#### `source_snapshot`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `project_id` | 所属项目 |
| `seed_target_id` | 关联种子对象 |
| `source_type` | 来源类型 |
| `url` | 来源地址 |
| `title` | 页面标题 |
| `published_at` | 来源发布时间，可空 |
| `source_updated_at` | 来源更新日期，可空 |
| `content_hash` | 内容哈希 |
| `snapshot_path` | 快照路径 |
| `http_status` | 抓取状态码 |
| `capture_status` | 抓取状态 |
| `captured_at` | 抓取时间 |
| `version_no` | 快照版本号 |
| `retry_count` | 重试次数 |
| `error_message` | 错误信息 |
| `created_at` | 创建时间 |

建议索引：

- `project_id + seed_target_id`
- `url`
- `content_hash`

### 2.3 标准项层

#### `standard_term`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `term_type` | `organization` / `position` / `school` / `place` / `system` 等 |
| `raw_value` | 原始值 |
| `normalized_value` | 标准值 |
| `alias_group_id` | 别名组 |
| `parent_term_id` | 上级标准项 |
| `status` | 新发现 / 待确认 / 已标准化 / 已合并 / 已弃用 |
| `confidence` | 置信度 |
| `source_snapshot_id` | 发现来源 |
| `notes` | 备注 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

### 2.4 实体与事实层

#### `person`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `canonical_name` | 标准姓名 |
| `raw_name` | 原始姓名 |
| `gender` | 性别 |
| `birth_year` | 出生年 |
| `native_place_text` | 籍贯原文 |
| `status` | 实体状态 |
| `notes` | 备注 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `organization`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `canonical_name` | 标准机构名 |
| `raw_name` | 原始机构名 |
| `org_type` | 机构类型 |
| `system_term_id` | 所属体系标准项 |
| `parent_org_id` | 上级机构 |
| `status` | 实体状态 |
| `notes` | 备注 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `claim`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `source_snapshot_id` | 来源快照 |
| `claim_type` | 声明类型 |
| `raw_text` | 原文片段 |
| `asserted_time_text` | 原文中的时间表达 |
| `asserted_event_date` | 声明中的事件时间，可空 |
| `start_offset` | 起始位置 |
| `end_offset` | 结束位置 |
| `status` | 新抽取 / 待确认 / 已驳回 |
| `confidence` | 置信度 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `tenure_fact`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `person_id` | 人物 |
| `organization_id` | 机构 |
| `position_term_id` | 职务标准项 |
| `start_date` | 开始时间 |
| `end_date` | 结束时间 |
| `date_granularity` | 日期粒度 |
| `time_text_raw` | 原始时间表达 |
| `source_snapshot_id` | 来源 |
| `claim_id` | 事实声明 |
| `status` | 待确认 / 已标准化 / 已修正 / 已驳回 |
| `confidence` | 置信度 |
| `is_modified` | 是否人工修改 |
| `needs_recompute` | 是否待重算 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `education_fact`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `person_id` | 人物 |
| `school_term_id` | 学校标准项 |
| `program_name` | 项目或专业 |
| `degree_name` | 学位或层次 |
| `mentor_name` | 导师原文 |
| `start_date` | 开始时间 |
| `end_date` | 结束时间 |
| `date_granularity` | 日期粒度 |
| `time_text_raw` | 原始时间表达 |
| `source_snapshot_id` | 来源 |
| `claim_id` | 事实声明 |
| `status` | 事实状态 |
| `confidence` | 置信度 |
| `is_modified` | 是否人工修改 |
| `needs_recompute` | 是否待重算 |

#### `event_fact`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `person_id` | 人物，可空 |
| `organization_id` | 机构，可空 |
| `event_type` | 事件类型 |
| `event_title` | 事件标题 |
| `event_date` | 事件时间 |
| `event_end_date` | 结束时间，可空 |
| `date_granularity` | 日期粒度 |
| `time_text_raw` | 原始时间表达 |
| `raw_location` | 原始地点 |
| `source_snapshot_id` | 来源 |
| `claim_id` | 事实声明 |
| `status` | 事实状态 |
| `confidence` | 置信度 |
| `is_modified` | 是否人工修改 |
| `needs_recompute` | 是否待重算 |

#### `affiliation_fact`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `subject_type` | `person` / `organization` |
| `subject_id` | 主体 ID |
| `target_type` | `organization` / `system` / `place` |
| `target_id` | 目标 ID |
| `affiliation_type` | 隶属类型 |
| `start_date` | 开始时间 |
| `end_date` | 结束时间 |
| `date_granularity` | 日期粒度 |
| `time_text_raw` | 原始时间表达 |
| `source_snapshot_id` | 来源 |
| `status` | 状态 |
| `confidence` | 置信度 |

### 2.5 候选与结果层

#### `relation_candidate`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `subject_type` | `person` / `organization` |
| `subject_id` | 主体 ID |
| `object_type` | `person` / `organization` |
| `object_id` | 客体 ID |
| `relation_family` | 关系大类 |
| `relation_type` | 关系类型 |
| `rule_code` | 生成规则编码 |
| `strength_level` | 强度级别 |
| `confidence` | 置信度 |
| `effective_start_date` | 候选关系生效开始时间，可空 |
| `effective_end_date` | 候选关系生效结束时间，可空 |
| `evidence_summary` | 证据摘要 |
| `status` | 已生成 / 待确认 / 已接受 / 已驳回 / 待重算 |
| `needs_recompute` | 是否待重算 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `relation_result`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `subject_type` | 主体类型 |
| `subject_id` | 主体 ID |
| `object_type` | 客体类型 |
| `object_id` | 客体 ID |
| `relation_family` | 关系大类 |
| `relation_type` | 关系类型 |
| `result_level` | 候选 / 已确认 / 已修改 |
| `derivation_method` | 规则生成 / 人工确认 / 批量修正 |
| `confidence` | 置信度 |
| `effective_start_date` | 生效开始时间 |
| `effective_end_date` | 生效结束时间 |
| `confirmed_at` | 确认时间，可空 |
| `invalidated_at` | 失效时间，可空 |
| `is_modified` | 是否人工修改 |
| `needs_recompute` | 是否待重算 |
| `notes` | 备注 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

#### `timeline_event_result`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `person_id` | 人物 |
| `event_class` | `fact_event` / `derived_event` |
| `event_type` | 任命 / 调任 / 升迁 / 平调 / 降职 / 查办等 |
| `event_label` | 事件标签 |
| `event_date` | 事件时间 |
| `date_granularity` | 日期粒度 |
| `source_snapshot_id` | 来源，可空 |
| `related_fact_id` | 关联事实，可空 |
| `rule_code` | 派生规则编码，可空 |
| `confidence` | 置信度 |
| `result_level` | 候选 / 已确认 / 已修改 |
| `confirmed_at` | 确认时间，可空 |
| `is_modified` | 是否人工修改 |
| `needs_recompute` | 是否待重算 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

### 2.6 留痕层

#### `review_log`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `target_type` | 目标对象类型 |
| `target_id` | 目标对象 ID |
| `action_type` | 确认 / 驳回 / 修改 / 合并 / 弃用 |
| `change_set_id` | 关联变更集，可空 |
| `reason` | 修改原因 |
| `before_snapshot` | 修改前摘要 |
| `after_snapshot` | 修改后摘要 |
| `operator_name` | 操作者 |
| `created_at` | 创建时间 |

#### `change_set`

| 字段 | 说明 |
| --- | --- |
| `id` | 主键 |
| `change_type` | 单条修改 / 批量修改 / 自动修正 |
| `status` | 草稿 / 已提交 / 已应用 / 已归档 |
| `title` | 变更标题 |
| `scope_summary` | 影响范围摘要 |
| `reason` | 原因 |
| `affected_count` | 影响对象数 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

## 3. 关键关联关系

- `project` 1:N `seed_target`
- `seed_target` 1:N `source_snapshot`
- `source_snapshot` 1:N `claim`
- `claim` 1:N `tenure_fact` / `education_fact` / `event_fact`
- `person` / `organization` 参与多个事实
- 多个事实可生成多个 `relation_candidate`
- 多个候选可归并为 `relation_result`
- 事实和结果都可挂接 `review_log`
- 多条修改可归入一个 `change_set`
- 多条修改可能影响特定时间区间的结果重算

## 4. 首期必须先落的表

- `project`
- `seed_target`
- `source_snapshot`
- `standard_term`
- `person`
- `organization`
- `claim`
- `tenure_fact`
- `education_fact`
- `event_fact`
- `relation_candidate`
- `relation_result`
- `timeline_event_result`
- `review_log`
- `change_set`

## 5. 暂不做重实现的部分

- 完整图库主库
- 非首期领域的专属表
- 很细的权限和协作表
- 完整自定义关系系统

## 6. 下一步建议

后续进入更细设计时，可以继续补：

- 字段类型与约束
- 唯一键与复合索引
- 枚举值字典
- 页面读取视图草案
- `as_of_date` 查询视图草案
