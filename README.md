# 公开信息关系研究平台

本目录用于承载 `公开信息关系研究平台` 的项目文档、后续实现骨架和研究流程设计。

当前阶段结论如下：

- 单用户、面向个人研究者的公开信息关系研究工作台
- 首期目标不是全量覆盖，而是从少量公开信息较充分的种子对象出发，验证完整闭环
- 平台分析对象同时覆盖 `人-人`、`人-机构`、`机构-机构` 和人物时间线
- 首期坚持轻量化、分层化、可留痕、可重算

## 启动文档

建议优先阅读：

- `docs/project-overview-and-explanation-v1.md`
- `docs/mvp-progress-report-v1.md`
- `docs/current-project-status.md`
- `docs/user-manual-v1.md`
- `docs/frontend-manual-entry-delivery-v0.md`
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
- `docs/startup-freeze-summary-v1.md`
- `docs/zhejiang-direct-official-source-strengthening-v0.md`
- `docs/public-bulk-source-strategy-v0.md`
- `docs/leader-page-template-delivery-v0.md`
- `docs/announcement-list-template-delivery-v0.md`
- `docs/backend-hosted-showcase-delivery-v0.md`

## 当前项目状态

- 已完成 Gate A-E 的非编码方案确认
- 已形成首期 `PRD + 架构设计 + 实施路线 + 风险清单`
- 已补首期 `MVP backlog + 数据模型草案 + 规则清单 v0`
- 已补页面字段清单、枚举字典和规则样例
- 已补启动前必要条件清单
- 已补技术选型冻结建议
- 已补首批种子策略冻结建议
- 已补首批来源白名单与优先级冻结建议
- 已补首批标准项字典冻结建议
- 已补首批真值样本准备方案
- 已补浙江省首批样本槽位模板
- 已补浙江省首批实名样本名单 v0
- 已补浙江省首批样本包清单骨架
- 已补 `ZJ-M-01` 到 `ZJ-M-08` 的结构化真值样本文件
- 已补时间模型与时态规则
- 已补页面与数据表映射 v0
- 已补规则治理说明 v0
- 已补规则冲突与边界测试样例 v0
- 已补运行边界与留痕策略 v0
- 已补快照与日志规范 v0
- 已补启动前门槛状态面板 v0
- 已补规则测试样例 JSON 和日志样例 JSON
- 已完成 A/B/C/D/F/H 的启动前最终冻结确认
- 已完成 E/G 的启动前最终收口确认
- 已完成最小实现骨架设计确认
- 已完成前后端与数据库任务骨架初始化
- 已完成首批 migration 与 `init_app` 初始化脚本
- 已完成 `project / seed_target / source_snapshot` 主链路 CRUD
- 已完成真值样本导入入口首版
- 已完成标准项 / 任职事实只读列表首版
- 已完成人物页最小真实联动首版
- 已完成人物页基础时间线视图首版
- 已完成关系结果最小只读链路首版
- 已完成人物页轻量证据关联首版
- 已完成留痕与重算最小闭环首版
- 已完成时间线结果层只读链路首版
- 已完成任务执行与重算完成回写首版
- 已完成抓取任务真实执行首版
- 已完成标准项抽取任务真实接入首版
- 已完成事实抽取任务真实接入首版
- 已完成正文回退事实抽取首版
- 已完成任命公告正文抽取增强首版
- 已完成浙江主样本第一轮更直接正式来源补强
- 已完成浙江主样本第二轮更直接正式来源补强
- 已完成浙江备选样本来源补强首轮
- 已完成公开数据库 / 集中数据源策略首轮预研
- 已完成官方领导页 / 班子页集中抓取模板首版
- 已完成官方任免公告列表页集中抓取模板首版
- 已完成公告详情页自动抓取与抽取联动首版
- 已完成真值样本导入日期兼容修复
- 已完成多任命公告正文抽取首版
- 已完成最小自动关系生成首版
- 已完成最小自动时间线结果生成首版
- 已完成后端直托管前端展示首版
- 已完成关系结果批量改状态首版
- 已完成标准项批量改状态首版
- 已完成事实层批量改状态首版
- 已补当前情况总说明与 MVP 进度文档
- 已补用户使用手册 v1
- 已补前端使用说明入口首版
- 当前已进入代码骨架阶段
- 当前已进入 MVP 最后收口阶段
- 当前 MVP 主范围已完成
- 当前可通过单地址展示：`http://127.0.0.1:8000/`
- 下一步默认进入增强阶段：更通用正文级抽取、规则扩展、批量能力扩展与后台增强

## 目录说明

- `docs/`: 项目章程、PRD、架构设计、实施路线、状态文档和治理说明
- `data/`: 预留给后续样本数据、快照样例、结构化导出
- `scripts/`: 预留给后续采集、检查、导入导出和验证脚本
- `scripts/init_app.py`: 首批数据库初始化脚本
- `scripts/import_truth_samples.py`: 浙江样本基础记录导入脚本
- `scripts/run_pending_tasks.py`: 最小任务执行与重算完成回写脚本
- 来源页现已支持“加入抓取队列”，后台任务页可执行真实 `capture_source`
- 来源页现已支持“加入标准项抽取队列”，后台任务页可执行真实 `extract_terms`
- 来源页现已支持“加入事实抽取队列”，后台任务页可执行真实 `extract_facts`
- `backend/`: FastAPI、模型、任务、迁移和后端测试骨架
- `frontend/`: React 工作台骨架
- `infra/`: 基础设施配置预留
- `packages/`: 共享类型与常量预留

## 首期原则

- 从少量种子对象开始，不追求全国全量
- 抽取分两层：标准项识别确认、实例事实抽取发现
- 数据分五层：快照、事实、候选、结果、留痕
- 前台研究工作台与后台管理台分离
- 候选结果不直接等于最终结论
- 批量修改能力先预留底层，不做首期重实现
- 默认开发库已导入 `ZJ-M-01 / ZJ-M-02`，便于直接联调人物页、关系页和时间线结果页
