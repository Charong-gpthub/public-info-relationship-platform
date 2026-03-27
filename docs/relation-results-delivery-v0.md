# 关系结果最小只读链路交付记录 v0

## 本轮目标

- 以最小方式落地 `relation_result`
- 从真值样本 `expected-relations.json` 导入首批人-人关系结果
- 提供关系结果只读 API
- 提供前台关系页和人物页关系区块

## 本轮完成内容

- 新增迁移：
  - `20260321_0004_relation_result_read_model.py`
- 首批导入：
  - 从 `expected-relations.json` 导入 `person_person_relations`
  - 首批关系类型仅支持：
    - `same_leadership_team`
    - `formal_hierarchy`
    - `working_proximity`
- 新增只读接口：
  - `GET /api/workspace/relations`
  - `GET /api/workspace/persons/{seed_id}` 返回 `relations`
- 新增前台页面：
  - `/workspace/relations`
- 人物页新增：
  - `关系结果` 区块

## 影响文件

- `backend/models/entities.py`
- `backend/migrations/versions/20260321_0004_relation_result_read_model.py`
- `scripts/import_truth_samples.py`
- `backend/services/workspace.py`
- `backend/schemas/workspace.py`
- `backend/api/workspace.py`
- `backend/tests/test_import_truth_samples.py`
- `backend/tests/test_workspace_relation_api.py`
- `backend/tests/test_workspace_person_api.py`
- `backend/tests/test_init_app.py`
- `frontend/src/types/workspace.ts`
- `frontend/src/lib/api.ts`
- `frontend/src/workspace/RelationsPage.tsx`
- `frontend/src/workspace/PersonPage.tsx`
- `frontend/src/app/routes.tsx`
- `frontend/src/app/AppShell.tsx`
- `frontend/tests/workspace-pages-smoke.test.mjs`

## 验证结果

- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过
- `python scripts/init_app.py` 已将默认库升级到 `20260321_0004`

## 当前边界

- 未引入 `relation_candidate`
- 未引入关系编辑
- 未引入图谱视图
- 未引入自动规则生成
- 人物页关系结果仍是轻量列表，不做复杂证据展开

## 下一步建议

- 做人物页来源与时间线之间的轻量证据关联
- 或继续推进时间线结果层 / 留痕与重算闭环
