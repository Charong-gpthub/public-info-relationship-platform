# 枚举字典 v0

## 1. 目标

本字典用于统一首期实现中会反复出现的状态值、类型值和规则分类，降低后续页面、数据表和规则实现之间的歧义。

原则：

- 先统一高频基础枚举
- 保持值域可扩展
- 不为未来所有领域一次性做全

## 2. 项目与种子

### 2.1 `project.status`

| 值 | 说明 |
| --- | --- |
| `draft` | 草稿 |
| `active` | 进行中 |
| `paused` | 暂停 |
| `archived` | 已归档 |

### 2.2 `seed_target.seed_type`

| 值 | 说明 |
| --- | --- |
| `person` | 人物 |
| `organization` | 机构 |

### 2.3 `seed_target.priority`

| 值 | 说明 |
| --- | --- |
| `high` | 高优先级 |
| `medium` | 中优先级 |
| `low` | 低优先级 |

### 2.4 `seed_target.status`

| 值 | 说明 |
| --- | --- |
| `new` | 新建 |
| `processing` | 处理中 |
| `ready` | 已具备研究基础 |
| `paused` | 暂停扩展 |
| `closed` | 已关闭 |

### 2.5 `seed_target.domain_profile`

| 值 | 说明 |
| --- | --- |
| `official_public` | 官员公开关系 |
| `military_public` | 军队公开关系 |
| `custom` | 自定义研究域 |

## 3. 来源与快照

### 3.1 `source_snapshot.source_type`

| 值 | 说明 |
| --- | --- |
| `web_page` | 网页详情页 |
| `web_list` | 网页列表页 |
| `pdf` | PDF 文档 |
| `attachment` | 附件 |
| `image` | 图片 |
| `manual_note` | 手工录入说明 |

### 3.2 `source_snapshot.capture_status`

| 值 | 说明 |
| --- | --- |
| `pending` | 待抓取 |
| `success` | 抓取成功 |
| `failed` | 抓取失败 |
| `stale` | 待更新 |
| `archived` | 已归档 |

## 4. 标准项

### 4.1 `standard_term.term_type`

| 值 | 说明 |
| --- | --- |
| `organization` | 机构 |
| `position` | 职务 |
| `school` | 学校 |
| `place` | 地点 |
| `system` | 体系 |

### 4.2 `standard_term.status`

| 值 | 说明 |
| --- | --- |
| `new` | 新发现 |
| `pending_review` | 待确认 |
| `normalized` | 已标准化 |
| `merged` | 已合并 |
| `deprecated` | 已弃用 |

## 5. 事实与声明

### 5.1 `claim.claim_type`

| 值 | 说明 |
| --- | --- |
| `tenure` | 任职声明 |
| `education` | 教育声明 |
| `event` | 事件声明 |
| `affiliation` | 归属声明 |
| `profile` | 简历基础声明 |

### 5.2 `fact.status`

适用于 `tenure_fact`、`education_fact`、`event_fact`、`affiliation_fact`

| 值 | 说明 |
| --- | --- |
| `new` | 新抽取 |
| `pending_review` | 待确认 |
| `normalized` | 已标准化 |
| `modified` | 已修正 |
| `rejected` | 已驳回 |

### 5.3 `date_granularity`

| 值 | 说明 |
| --- | --- |
| `year` | 年 |
| `month` | 月 |
| `day` | 日 |
| `unknown` | 未知 |

## 6. 关系与结果

### 6.1 `relation_family`

| 值 | 说明 |
| --- | --- |
| `person_person` | 人-人 |
| `person_organization` | 人-机构 |
| `organization_organization` | 机构-机构 |

### 6.2 `relation_type`

首期建议值：

| 值 | 说明 |
| --- | --- |
| `formal_hierarchy` | 正式层级 |
| `working_proximity` | 工作接近 |
| `same_organization` | 同机构 |
| `same_leadership_team` | 同班子 |
| `education_link` | 教育关系 |
| `task_link` | 任务 / 事件关系 |
| `regional_link` | 地域关系 |
| `succession` | 接续关系 |
| `tenure_in` | 任职于机构 |
| `affiliated_to` | 隶属于机构或体系 |
| `study_in` | 就读 / 培训于 |
| `transfer_to` | 调入 / 流向 |
| `org_hierarchy` | 机构上下级 |
| `same_system` | 同体系 |
| `peer_organization` | 平行机构 |
| `org_successor` | 承接关系 |

### 6.3 `relation_candidate.status`

| 值 | 说明 |
| --- | --- |
| `generated` | 已生成 |
| `pending_review` | 待确认 |
| `accepted` | 已接受 |
| `rejected` | 已驳回 |
| `pending_recompute` | 待重算 |

### 6.4 `relation_result.result_level`

| 值 | 说明 |
| --- | --- |
| `candidate` | 候选 |
| `confirmed` | 已确认 |
| `modified` | 已修改 |
| `invalidated` | 已失效 |

### 6.5 `derivation_method`

| 值 | 说明 |
| --- | --- |
| `rule_generated` | 规则生成 |
| `manual_confirmed` | 人工确认 |
| `manual_modified` | 人工修改 |
| `batch_modified` | 批量修改 |

## 7. 时间线

### 7.1 `timeline_event_result.event_class`

| 值 | 说明 |
| --- | --- |
| `fact_event` | 事实事件 |
| `derived_event` | 派生事件 |

### 7.2 `timeline_event_result.event_type`

| 值 | 说明 |
| --- | --- |
| `appointment` | 任命 |
| `removal` | 免职 |
| `transfer` | 调任 |
| `promotion` | 升迁 |
| `lateral_transfer` | 平调 |
| `demotion` | 降职 |
| `secondment` | 挂职 |
| `training` | 培训 |
| `investigation` | 查办 / 调查 |
| `sentence` | 判刑 |

## 8. 留痕与变更

### 8.1 `review_log.action_type`

| 值 | 说明 |
| --- | --- |
| `confirm` | 确认 |
| `reject` | 驳回 |
| `modify` | 修改 |
| `merge` | 合并 |
| `deprecate` | 弃用 |

### 8.2 `change_set.change_type`

| 值 | 说明 |
| --- | --- |
| `single_edit` | 单条修改 |
| `batch_edit` | 批量修改 |
| `auto_fix` | 自动修正 |

### 8.3 `change_set.status`

| 值 | 说明 |
| --- | --- |
| `draft` | 草稿 |
| `submitted` | 已提交 |
| `applied` | 已应用 |
| `archived` | 已归档 |

## 9. 统一辅助枚举

### 9.1 `confidence`

| 值 | 说明 |
| --- | --- |
| `low` | 低 |
| `medium` | 中 |
| `high` | 高 |

### 9.2 `yes_no_flag`

| 值 | 说明 |
| --- | --- |
| `true` | 是 |
| `false` | 否 |

## 10. 下一步建议

后续可以继续补：

- 机构类型字典
- 职务类型字典
- 来源优先级字典
- 关系强度分档字典
