# 人物页最小真实联动交付记录 v0

## 本轮目标

- 为已导入真值样本提供最小人物聚合读取接口
- 在前台增加最小人物页
- 从种子页提供进入人物页的真实入口
- 保持边界轻量，不引入关系结果层和时间线结果层

## 本轮完成内容

- 新增后端聚合接口：
  - `GET /api/workspace/persons/{seed_id}`
- 聚合内容包括：
  - `seed`
  - `person`
  - `tenure_facts`
  - `sources`
  - `term_summary`
- 新增前台页面：
  - `/workspace/persons/:seedId`
- 种子页增加“查看人物”入口

## 影响文件

- `backend/api/workspace.py`
- `backend/services/workspace.py`
- `backend/schemas/workspace.py`
- `backend/tests/test_workspace_person_api.py`
- `frontend/src/app/routes.tsx`
- `frontend/src/lib/api.ts`
- `frontend/src/types/workspace.ts`
- `frontend/src/workspace/SeedsPage.tsx`
- `frontend/src/workspace/PersonPage.tsx`
- `frontend/tests/workspace-pages-smoke.test.mjs`

## 验证结果

- `python -m unittest backend.tests.test_workspace_person_api` 通过
- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过

## 当前边界

- 未引入关系结果层
- 未引入时间线结果层
- 未提供人物页编辑能力
- 未提供机构详情联动
- 未提供多入口人物导航

## 下一步建议

- 做人物页基础时间线视图
- 或进入关系结果最小只读链路
