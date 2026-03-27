# 主链路 CRUD 交付 v0

## 1. 当前结论

主链路 CRUD 已完成首版实现，并已通过后端测试与前端构建验证。

本轮覆盖对象：

- `project`
- `seed_target`
- `source_snapshot`

## 2. 后端已实现内容

### 2.1 API

- `GET /api/workspace/projects`
- `POST /api/workspace/projects`
- `PATCH /api/workspace/projects/{id}`
- `GET /api/workspace/seeds`
- `POST /api/workspace/seeds`
- `PATCH /api/workspace/seeds/{id}`
- `GET /api/workspace/sources`
- `POST /api/workspace/sources`
- `PATCH /api/workspace/sources/{id}`

### 2.2 关键支撑

- 测试数据库注入能力
- `workspace` schema
- `workspace` service 层
- `20260321_0002` 增量 migration

## 3. 前端已实现内容

### 3.1 页面

- 项目页
- 种子页
- 来源页

### 3.2 能力

- 列表查询
- 新建记录
- 轻量修改
- 项目筛选种子
- 项目 / 种子筛选来源

## 4. 本轮验证

- 后端测试通过
- 前端工作台页面烟雾测试通过
- 前端 `typecheck` 通过
- 前端 `build` 通过
- 默认数据库已升级到 `20260321_0002`

## 5. 当前边界

- 不做删除
- 不做批量修改
- 不做真值样本导入
- 不做关系与时间线 CRUD
- 不做人物页、机构页真实联动

## 6. 下一步建议

建议下一轮进入：

1. 真值样本导入入口
2. `standard_term / tenure_fact` 只读列表
3. 前台工作台增加跨页跳转与联动
4. 关系与时间线第二批 schema 规划

