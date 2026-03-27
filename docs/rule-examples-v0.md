# 规则样例 v0

## 1. 目标

本文件不是完整规则实现说明，而是为首批规则提供“输入-判断-输出”的例子，帮助后续编码、测试和页面联调时保持一致理解。

## 2. 标准项规则样例

### 样例 1：`ST-ORG-01` 机构名标准化

输入：

- 原文 1：`中共某市委组织部`
- 原文 2：`某市委组织部`

判断：

- 两者在公开语境中指向同一机构
- 保留完整标准值，兼容简称

输出：

- `raw_value`：分别记录两条原文
- `normalized_value`：`中共某市委组织部`
- `term_type`：`organization`
- `status`：`normalized`

### 样例 2：`ST-POS-01` 职务名标准化

输入：

- 原文：`市委常委、组织部部长`

判断：

- 允许拆成两个职务标准项
- 或先保留为复合职务原文，后续根据事实层拆分

输出：

- 标准项 1：`市委常委`
- 标准项 2：`组织部部长`

## 3. 事实抽取规则样例

### 样例 3：`FT-TEN-01` 任职事实抽取

输入原文：

`2018年1月至2021年3月，任某市副市长。`

判断：

- 人物来自当前简历主体
- 机构为 `某市人民政府`
- 职务为 `副市长`
- 时间粒度为月

输出：

- `tenure_fact`
  - `person_id`
  - `organization_id`
  - `position_term_id`
  - `start_date = 2018-01`
  - `end_date = 2021-03`
  - `date_granularity = month`

### 样例 4：`FT-EDU-01` 教育事实抽取

输入原文：

`1998年9月至2002年7月在某大学法学院法学专业学习。`

判断：

- 学校标准项为 `某大学`
- 项目 / 专业保留 `法学专业`

输出：

- `education_fact`
  - `school_term_id`
  - `program_name = 法学专业`
  - `start_date = 1998-09`
  - `end_date = 2002-07`

## 4. 关系规则样例

### 样例 5：`RL-PP-ORG-01` 同机构关系

输入：

- A 在 `2018-01` 到 `2021-03` 任某市副市长
- B 在 `2019-02` 到 `2022-06` 任某市政府秘书长

判断：

- 两人存在同一机构时间重叠
- 先生成同机构候选关系
- 不直接推导更强关系

输出：

- `relation_candidate`
  - `relation_family = person_person`
  - `relation_type = same_organization`
  - `rule_code = RL-PP-ORG-01`
  - `status = generated`

### 样例 6：`RL-PP-PROX-01` 工作接近关系

输入：

- 公开报道明确写明 B 曾任 A 的秘书

判断：

- 归入 `working_proximity`
- 不混同普通正式上下级

输出：

- `relation_result`
  - `relation_type = working_proximity`
  - `derivation_method = manual_confirmed` 或 `rule_generated`

### 样例 7：`RL-PP-SUC-01` 接续关系

输入：

- A 任某局局长至 `2021-05`
- B 自 `2021-06` 起任某局局长

判断：

- 同一机构、同一职务、前后时间相接

输出：

- `relation_candidate`
  - `relation_type = succession`

### 样例 8：`RL-OO-SYS-01` 同体系关系

输入：

- 某市委组织部
- 某市委宣传部

判断：

- 两者均归入市委条线
- 可生成同体系关系，但不等于上下级

输出：

- `relation_candidate`
  - `relation_family = organization_organization`
  - `relation_type = same_system`

## 5. 时间线规则样例

### 样例 9：`TL-FACT-01` 任命事件

输入原文：

`决定任命张某为某市副市长。`

判断：

- 原文直接披露任命

输出：

- `timeline_event_result`
  - `event_class = fact_event`
  - `event_type = appointment`

### 样例 10：`TL-DER-01` 升迁事件

输入：

- A 在 `2019-01` 任某县县长
- A 在 `2021-06` 任某市副市长

判断：

- 根据职务层级和机构层级比较，生成升迁派生事件
- 该事件为解释性结果，不替代原始任命事实

输出：

- `timeline_event_result`
  - `event_class = derived_event`
  - `event_type = promotion`
  - `rule_code = TL-DER-01`

### 样例 11：`TL-DER-02` 平调事件

输入：

- A 从某市甲区区长调任某市乙区区长

判断：

- 层级相同，岗位变化

输出：

- `timeline_event_result`
  - `event_type = lateral_transfer`

### 样例 12：`TL-FACT-04` 查办事件

输入原文：

`张某涉嫌严重违纪违法，目前正接受纪律审查和监察调查。`

判断：

- 来源直接披露调查处理
- 作为事实事件记录

输出：

- `timeline_event_result`
  - `event_class = fact_event`
  - `event_type = investigation`

## 6. 留痕与重算样例

### 样例 13：单条修改

输入：

- 研究者把某条 `tenure_fact` 的结束时间从 `2021-03` 改为 `2021-04`

输出：

- `review_log`
  - `action_type = modify`
- `tenure_fact.is_modified = true`
- `tenure_fact.needs_recompute = true`

### 样例 14：批量修改

输入：

- 研究者批量把一组 `某市委组织部` 的简称归并到标准项

输出：

- 生成一个 `change_set`
- 关联多条 `review_log`
- 相关事实和关系打上 `needs_recompute`

## 7. 样例使用边界

- 样例只用于统一首期理解
- 不代表所有情况都能直接机械套用
- 后续仍需补规则冲突处理和例外场景
