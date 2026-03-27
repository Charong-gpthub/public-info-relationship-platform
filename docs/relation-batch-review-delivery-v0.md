# 关系结果批量改状态交付记录 v0

日期：`2026-03-21`

## 本轮目标

- 为 `relation_result` 增加最小批量改状态能力
- 动作必须写入 `change_set` 和 `review_log`
- 提供后台最小管理页，不引入候选关系和图谱编辑

## 本轮实现

### 后端

- 新增 `POST /api/admin/relations/batch-status`
- 支持按一组 `relation_result.id` 批量更新 `status`
- 每次批量操作都会：
  - 创建一个 `change_set`
  - 为每条关系结果写入一条 `review_log`

### 前端

- 新增后台页面：`/admin/relation-reviews`
- 支持：
  - 按样本 ID / 关系类型 / 人物名过滤
  - 勾选多条关系结果
  - 批量标记为 `confirmed`
  - 批量标记为 `rejected`

## 边界

- 本轮不引入 `relation_candidate`
- 本轮不做关系编辑明细页
- 本轮不做图谱视图
- 本轮不做批量回滚
- 本轮不扩到标准项、来源、事实等其他对象

## 回归说明

- 因浙江主样本第一轮正式来源补强已新增 `S3 / S4` 来源，旧测试里关于 `ZJ-M-01 / ZJ-M-02` 来源条数为 `2` 的假设已同步更新为 `3`
- 任职事实的 `evidence_sources` 引用范围未变，仍按 `facts.json` 中的 `source_refs` 返回

## 验证结果

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_batch_update_relation_results_creates_change_set_and_review_logs`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

## 当前结论

- 关系结果已经不再只是只读展示，后台具备了最小批量审核动作
- 审计与变更集链路继续保持完整
- 下一步更适合把批量动作扩到更多对象，或继续推进真实抓取与抽取接入
