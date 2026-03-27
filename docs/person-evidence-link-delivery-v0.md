# 人物页轻量证据关联交付记录 v0

统计日期：`2026-03-21`

## 1. 本轮目标

- 在不引入 `claim` 层和独立证据页的前提下，把人物页中的任职事实与基础时间线回链到来源。
- 继续保持单接口聚合、轻量字段、可解释展示。

## 2. 本轮实现

- 新增迁移：
  - `20260321_0005_tenure_fact_source_refs`
- `tenure_fact` 新增字段：
  - `source_refs_json`
- 真值样本导入：
  - 从 `facts.json -> tenure_facts[*].source_refs` 写入 `source_refs_json`
- 人物聚合接口：
  - `GET /api/workspace/persons/{seed_id}` 新增
    - `tenure_facts[*].evidence_sources`
    - `timeline_items[*].evidence_sources`
- 人物页：
  - 任职事实表新增 `证据来源`
  - 基础时间线表新增 `证据来源`
  - 证据来源以 `source_ref + source_url` 轻量展示

## 3. 本轮边界

- 不引入 `claim`
- 不做独立证据接口
- 不做原文高亮
- 不做快照预览
- 不做关系结果证据关联

## 4. 关键文件

- `backend/migrations/versions/20260321_0005_tenure_fact_source_refs.py`
- `backend/models/entities.py`
- `backend/services/workspace.py`
- `backend/schemas/workspace.py`
- `scripts/import_truth_samples.py`
- `frontend/src/workspace/PersonPage.tsx`
- `frontend/src/types/workspace.ts`
- `backend/tests/test_import_truth_samples.py`
- `backend/tests/test_workspace_person_api.py`
- `frontend/tests/workspace-pages-smoke.test.mjs`

## 5. 验证结果

- `python -m unittest backend.tests.test_import_truth_samples` 通过
- `python -m unittest backend.tests.test_workspace_person_api` 通过
- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过

补充说明：

- 默认数据库已通过 `python scripts/init_app.py` 升级到当前 migration head `20260321_0005`
- 前端构建仍有非阻塞的 chunk size warning

## 6. 当前意义

- 这轮完成后，人物页已经不只是“看事实”，而是能直接看到“事实和时间线来自哪些来源”。
- MVP 距离可实际试用又近了一步，但留痕、重算、后台闭环仍然是后续关键缺口。
