# 标准项与任职事实只读列表交付 v0

## 1. 当前结论

标准项页和事实页已经接入真实后端数据，首版只读链路完成。

本轮目标是把真值样本导入后的基础数据真正展示到前台工作台，为后续人物页、关系页和时间线页联动打底。

## 2. 本轮范围

已覆盖：

- `GET /api/workspace/terms`
- `GET /api/workspace/tenure-facts`
- 前台 `标准项页`
- 前台 `事实页`

未覆盖：

- 编辑 / 删除
- `education_fact / event_fact / affiliation_fact`
- 关系结果层
- 时间线结果层

## 3. 关键实现

### 3.1 后端

- `workspace` 路由新增：
  - `GET /api/workspace/terms`
  - `GET /api/workspace/tenure-facts`
- `workspace` service 新增：
  - `list_terms`
  - `list_tenure_facts`
- 任职事实接口返回最小关联展示字段：
  - `person_name`
  - `organization_name`
  - `position_name`

### 3.2 前端

- 新增页面：
  - `frontend/src/workspace/TermsPage.tsx`
  - `frontend/src/workspace/FactsPage.tsx`
- 新增 API client：
  - `listTerms`
  - `listTenureFacts`
- 新增前端类型：
  - `StandardTerm`
  - `TenureFact`
- 路由与菜单已接入：
  - `/workspace/terms`
  - `/workspace/facts`

## 4. 当前过滤能力

- 标准项：
  - `sample_id`
  - `term_type`
- 任职事实：
  - `sample_id`
  - `person_name`
  - `organization_name`

## 5. 本轮验证

- 后端新增测试：
  - `backend/tests/test_workspace_read_api.py`
- 已验证：
  - 后端全量测试通过
  - 前端烟雾测试通过
  - 前端 `typecheck` 通过
  - 前端 `build` 通过

## 6. 当前边界

- 不提供编辑能力
- 不提供删除能力
- 不做分页和全文检索
- 不做人物页、机构页深度联动
- 不做关系与时间线结果展示

## 7. 下一步建议

建议下一轮进入：

1. 人物页最小真实联动
2. 标准项页和事实页增加跨页跳转
3. 第二批 schema：关系结果与时间线结果
