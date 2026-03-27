# 人物页基础时间线视图交付记录 v0

## 本轮目标

- 在不引入 `timeline_event_result` 的前提下，为人物页提供基础时间线视图
- 只复用当前已导入的 `tenure_fact`
- 保持时间线逻辑轻量、可解释

## 本轮完成内容

- 在人物聚合接口中新增 `timeline_items`
- 时间线数据来源仅为 `tenure_fact`
- 时间线排序规则：
  - 有 `start_date` 的项按 `start_date` 倒序
  - 无 `start_date` 的项排在最后
- 人物页新增“基础时间线”区块

## 影响文件

- `backend/services/workspace.py`
- `backend/schemas/workspace.py`
- `backend/tests/test_workspace_person_api.py`
- `frontend/src/types/workspace.ts`
- `frontend/src/workspace/PersonPage.tsx`
- `frontend/tests/workspace-pages-smoke.test.mjs`

## 验证结果

- `python -m unittest backend.tests.test_workspace_person_api` 通过
- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过

## 当前边界

- 未引入 `timeline_event_result`
- 未引入派生事件
- 未做图形化时间轴
- 未做时间冲突智能消解

## 下一步建议

- 做关系结果最小只读链路
- 或补人物页来源与时间线之间的证据关联
