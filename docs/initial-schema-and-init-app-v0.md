# 首批落表与初始化脚本 v0

## 1. 当前结论

首批数据库 migration 和初始化脚本已经落地，并通过了最小验证。

本阶段只覆盖首批核心表和最小默认数据，不进入关系、时间线和留痕结果层。

## 2. 首批 migration 表

- `project`
- `seed_target`
- `source_snapshot`
- `standard_term`
- `person`
- `organization`
- `tenure_fact`
- `task_run`

说明：

- Alembic 版本号：`20260321_0001`
- 结果层与留痕层对象仍保留在模型中，但未进入首个 migration

## 3. 初始化脚本

入口：

- `python scripts/init_app.py`

脚本职责：

- 检查并创建数据库目录
- 执行首批 migration
- 对旧开发库执行兼容性 `stamp`
- 写入基础标准字典
- 创建默认空白项目 `浙江省党政主样本 v0`

## 4. 默认写入的数据

### 4.1 标准字典

- `time_granularity`
- `system_type`
- `org_type`
- `position_type`

### 4.2 默认项目

- `name`: `浙江省党政主样本 v0`
- `slug`: `zhejiang-party-gov-main-samples-v0`

## 5. 当前验证结果

- 后端测试通过
- `init_app.py` 可执行
- 默认数据库 `data/app.db` 已成功进入可用状态
- 旧开发库可通过 `stamped_legacy` 方式接入 Alembic 版本管理

## 6. 非目标

- 不导入真值样本
- 不生成关系结果
- 不生成时间线结果
- 不实现抓取与抽取
- 不实现第二版 migration

## 7. 下一步建议

建议下一阶段进入：

1. `project / seed_target / source_snapshot` 最小 CRUD
2. 真值样本导入入口
3. `standard_term / tenure_fact` 列表查询
4. 第二版 migration 规划

