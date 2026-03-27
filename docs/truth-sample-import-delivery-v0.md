# 真值样本导入入口交付 v0

## 1. 当前结论

真值样本导入入口已经完成首版实现，并通过了后端测试与脚本级烟雾验证。

本轮目标是把首批浙江样本包中的基础记录，幂等导入系统核心表，为下一轮标准项、事实和人物页只读联调打底。

## 2. 本轮范围

已覆盖：

- `project`
- `seed_target`
- `source_snapshot`
- `standard_term`
- `tenure_fact`
- 支撑性 `person / organization`

未覆盖：

- `expected-relations.json`
- `expected-timeline.json`
- `claim`
- 结果层对象

## 3. 关键实现

### 3.1 增量 migration

- Alembic 版本：`20260321_0003`
- 新增字段：
  - `sample_id`
  - `external_key`
- 覆盖表：
  - `seed_target`
  - `source_snapshot`
  - `standard_term`
  - `person`
  - `organization`
  - `tenure_fact`

### 3.2 导入脚本

入口：

- `python scripts/import_truth_samples.py --sample-id ZJ-M-01`

支持：

- 导入单个样本
- 按 manifest 导入一组样本
- 重复导入幂等更新
- 输出新增 / 更新 / 跳过摘要

### 3.3 当前导入策略

- 样本级标识直接使用样本目录 ID
- 记录级标识使用稳定 `external_key`
- 来源数据从 `sources.md` 解析
- 标准项从 `standard-terms.json` 导入
- 任职事实从 `facts.json` 的 `tenure_facts` 导入

## 4. 本轮验证

- 新增后端测试：
  - `backend/tests/test_import_truth_samples.py`
- 已验证：
  - 单样本导入成功
  - 重复导入幂等
  - 后端全量测试通过，测试输出无额外 `ResourceWarning`
  - 脚本烟雾验证通过

## 5. 当前边界

- 不导入关系结果
- 不导入时间线结果
- 不做样本差异报告
- 不做自动回滚
- 不做真值样本前台导入 UI

## 6. 已知剩余项

- 当前仅导入 `tenure_facts`，`education_facts / event_facts / affiliation_facts` 仍待后续批次
- 默认主库尚未自动导入浙江样本，只完成了导入入口和烟雾验证

## 7. 下一步建议

建议下一轮进入：

1. `standard_term / tenure_fact` 只读列表 API
2. 前台标准项页和事实页最小真实联动
3. 再规划关系与时间线结果层第二批 schema
