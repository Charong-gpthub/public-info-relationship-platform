# 当前项目状态

## 项目名称

- 公开信息关系研究平台

## 当前阶段

- 主链路 CRUD 已完成
- 真值样本导入入口已完成
- 标准项 / 任职事实只读列表已完成
- 人物页最小真实联动已完成
- 人物页基础时间线视图已完成
- 关系结果最小只读链路已完成
- 人物页轻量证据关联已完成
- 留痕与重算最小闭环已完成
- 时间线结果层只读链路已完成
- 任务执行与重算完成回写已完成
- 抓取任务真实执行首版已完成
- 标准项抽取任务真实接入首版已完成
- 事实抽取任务真实接入首版已完成
- 正文回退事实抽取首版已完成
- 任命公告正文抽取增强首版已完成
- 事实层批量改状态首版已完成
- 浙江主样本更直接正式来源补强（第一轮）已完成
- 浙江主样本更直接正式来源补强（第二轮）已完成
- 浙江备选样本来源补强（首轮）已完成
- 公开数据库 / 集中数据源策略首轮预研已完成
- 官方领导页 / 班子页集中抓取模板首版已完成
- 官方任免公告列表页集中抓取模板首版已完成
- 公告详情页自动抓取与抽取联动首版已完成
- 真值样本导入日期兼容修复已完成
- 多任命公告正文抽取首版已完成
- 最小自动关系生成首版已完成
- 最小自动时间线结果生成首版已完成
- 后端直托管前端展示首版已完成
- 用户使用手册 v1 已完成
- 前端使用说明入口首版已完成
- 关系结果批量改状态首版已完成
- 标准项批量改状态首版已完成
- Gate A-E 已全部确认完成
- 启动前 A-H 门槛已全部收口
- 当前已完成最小实现骨架设计确认、首批代码骨架落盘、数据库初始化、主链路 CRUD 首版、真值样本导入入口首版、标准项 / 任职事实只读列表首版、人物页最小真实联动首版、人物页基础时间线视图首版、关系结果最小只读链路首版、人物页轻量证据关联首版、留痕与重算最小闭环首版、时间线结果层只读链路首版，以及任务执行与重算完成回写首版
- 浙江主样本第一轮更直接正式来源补强已完成并落入 `ZJ-M-01` 到 `ZJ-M-08` 的来源包
- 后台关系审核页与 `relation_result` 批量改状态首版已完成
- 后台事实审核页与 `tenure_fact` 批量改状态首版已完成
- 当前综合完成度判断：
  - 按可演示 / 可联调口径约 `100%`
  - 按可实际试用 MVP 口径约 `100%`

## 已确认的核心结论

- 单用户、个人研究者导向
- 轻量化首发，从少量种子对象验证主流程
- 处理闭环包括：采集、清洗、确认、加工、分析、人工修正、展示查询
- 数据分层包括：原始快照层、基本事实层、关系候选层、结果判断层、审核/版本层
- 抽取分两层：标准项识别确认、具体案例抽取发现
- 分析对象包括：`人-人`、`人-机构`、`机构-机构`、人物时间线
- 前台研究工作台和后台管理台清晰分离

## 当前已完成文档与样本文件

- `README.md`
- `docs/project-charter.md`
- `docs/product-requirements.md`
- `docs/system-architecture.md`
- `docs/implementation-roadmap.md`
- `docs/mvp-backlog.md`
- `docs/data-model-draft.md`
- `docs/rule-catalog-v0.md`
- `docs/page-field-matrix.md`
- `docs/enum-dictionary-v0.md`
- `docs/rule-examples-v0.md`
- `docs/startup-readiness-checklist.md`
- `docs/technology-selection-freeze.md`
- `docs/seed-strategy-freeze.md`
- `docs/source-whitelist-freeze.md`
- `docs/standard-dictionary-freeze.md`
- `docs/truth-sample-preparation-plan.md`
- `docs/zhejiang-sample-slots-v0.md`
- `docs/zhejiang-truth-sample-roster-v0.md`
- `docs/time-model-and-temporal-rules.md`
- `docs/page-data-mapping-v0.md`
- `docs/rule-governance-v0.md`
- `docs/rule-conflict-and-boundary-test-cases-v0.md`
- `docs/runtime-boundaries-v0.md`
- `docs/snapshot-and-log-spec-v0.md`
- `docs/startup-readiness-status-v0.md`
- `docs/startup-freeze-candidates-v0.md`
- `docs/startup-freeze-summary-v1.md`
- `docs/data-classification.md`
- `docs/security-checklist.md`
- `docs/privacy-notes.md`
- `docs/workspace-separation.md`
- `docs/truth-sample-import-delivery-v0.md`
- `docs/workspace-read-lists-delivery-v0.md`
- `docs/person-page-delivery-v0.md`
- `docs/person-timeline-delivery-v0.md`
- `docs/relation-results-delivery-v0.md`
- `docs/person-evidence-link-delivery-v0.md`
- `docs/audit-recompute-loop-delivery-v0.md`
- `docs/timeline-result-read-delivery-v0.md`
- `docs/task-execution-recompute-delivery-v0.md`
- `docs/capture-source-task-delivery-v0.md`
- `docs/extract-terms-task-delivery-v0.md`
- `docs/extract-facts-task-delivery-v0.md`
- `docs/body-fact-extraction-delivery-v0.md`
- `docs/appointment-notice-body-extraction-delivery-v0.md`
- `docs/zhejiang-direct-official-source-strengthening-v0.md`
- `docs/zhejiang-direct-official-source-strengthening-v1.md`
- `docs/zhejiang-backup-source-strengthening-v0.md`
- `docs/public-bulk-source-strategy-v0.md`
- `docs/leader-page-template-delivery-v0.md`
- `docs/announcement-list-template-delivery-v0.md`
- `docs/announcement-detail-auto-chain-delivery-v0.md`
- `docs/truth-sample-import-date-compatibility-delivery-v0.md`
- `docs/multi-appointment-body-extraction-delivery-v0.md`
- `docs/auto-build-relations-delivery-v0.md`
- `docs/auto-build-timeline-delivery-v0.md`
- `docs/backend-hosted-showcase-delivery-v0.md`
- `docs/relation-batch-review-delivery-v0.md`
- `docs/term-batch-review-delivery-v0.md`
- `docs/fact-batch-review-delivery-v0.md`
- `docs/project-overview-and-explanation-v1.md`
- `docs/mvp-progress-report-v1.md`
- `docs/user-manual-v1.md`
- `docs/frontend-manual-entry-delivery-v0.md`
- `data/truth-samples/zhejiang-v0/sample-index.md`
- `data/truth-samples/zhejiang-v0/manifest-v0.json`
- `data/truth-samples/zhejiang-v0/sample-template.json`
- `data/truth-samples/zhejiang-v0/ZJ-M-01/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-02/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-03/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-04/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-05/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-06/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-07/*`
- `data/truth-samples/zhejiang-v0/ZJ-M-08/*`
- `data/truth-samples/zhejiang-v0/ZJ-B-01/*`
- `data/truth-samples/zhejiang-v0/ZJ-B-03/*`
- `data/truth-samples/zhejiang-v0/ZJ-B-04/*`
- `data/snapshots/README.md`
- `data/snapshots/zhejiang/index/capture-batch-zj-main-v0.md`
- `data/snapshots/zhejiang/index/capture-batch-zj-backup-v0.md`
- `data/test-cases/rules-v0/*`
- `data/log-examples/*`

## 当前未完成事项

- MVP 主范围已完成
- 当前剩余均属于增强项：
  - 规则冲突与边界测试样例扩充
  - 快照目录与日志样例扩充
  - 更通用的正文级抽取与自动生成增强
  - 自动关系生成规则扩展到更多关系类型
  - 自动时间线结果生成增强到派生事件层
  - 后台任务、日志、变更集的增强能力
  - 批量修改与批量确认扩展到更多对象

## 当前已完成的骨架验证

- 后端最小测试通过
- 前端路由烟雾测试通过
- 前端 `typecheck` 通过
- 前端 `build` 通过
- 首批 migration 测试通过
- `python scripts/init_app.py` 可执行
- 主链路 CRUD API 测试通过
- 工作台三页烟雾测试通过
- 真值样本导入测试通过
- 真值样本导入脚本烟雾验证通过
- 标准项 / 任职事实只读 API 测试通过
- 标准项页 / 事实页烟雾测试通过
- 人物聚合 API 测试通过
- 人物页路由烟雾测试通过
- 人物页时间线排序测试通过
- 关系结果导入测试通过
- 关系结果只读 API 测试通过
- 关系页烟雾测试通过
- 默认库已导入 `ZJ-M-01 / ZJ-M-02`
- 人物页证据来源映射测试通过
- 人物页证据列烟雾测试通过
- 审计闭环 API 测试通过
- 后台任务 / 变更集 / 审计日志烟雾联通通过
- 时间线结果导入测试通过
- 时间线结果只读 API 测试通过
- 人物页时间线结果聚合测试通过
- 后台任务真实执行与完成回写测试通过
- 抓取任务入队与真实执行测试通过
- 标准项抽取任务入队与真实执行测试通过
- 事实抽取任务入队与真实执行测试通过
- 正文回退事实抽取测试通过
- 关系结果批量改状态 API 测试通过
- 标准项批量改状态 API 测试通过
- 事实层批量改状态 API 测试通过
- 公告列表拆分后的子详情页自动抓取与抽取联动测试通过
- 真值样本来源无发布时间兼容导入测试通过
- 多任命公告正文抽取测试通过
- 自动关系生成测试通过
- 自动时间线结果生成测试通过
- 浙江主样本第二轮正式来源补强已落入 `ZJ-M-01` 到 `ZJ-M-08` 的来源包
- 浙江备选样本首轮来源补强已落入 `ZJ-B-01 / ZJ-B-03 / ZJ-B-04` 的来源包
- 后台关系审核页烟雾测试通过
- 后台事实审核页烟雾测试通过
- 后台标准项审核页烟雾测试通过

## 下一步建议

- MVP 已完成，可进入试用与增强阶段
- 如果继续开发，优先顺序建议：
  - 更通用的正文级抽取与规则冲突样例扩充
  - 自动关系 / 自动时间线规则扩展
  - 批量修改 / 批量确认扩展到更多对象
  - 后台任务、日志、变更集增强
- 如果需要快速交接，优先阅读：
  - `docs/project-overview-and-explanation-v1.md`
  - `docs/mvp-progress-report-v1.md`
