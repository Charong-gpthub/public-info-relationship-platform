# 官方领导页 / 班子页集中抓取模板交付记录 v0

日期：`2026-03-22`

## 1. 本轮目标

把“公开数据库 / 集中数据源”策略中的第一条实现出来：

- 不等待统一公开数据库
- 先让系统具备处理 `官方领导页 / 领导班子页 / 机构负责人页` 的最小模板能力

本轮完成的是：

- `extract_terms` 可从领导页模板提取
  - 人名
  - 职务
  - 机构名
- `extract_facts` 可从领导页模板生成一条最小 `tenure_fact`

## 2. 本轮范围

### 2.1 已完成

- 官方领导页模板的最小标准项抽取
- 官方领导页模板的最小任职事实抽取
- 机构名可从标题尾段推断
- 与现有 `capture_source -> extract_terms -> extract_facts` 任务链路打通

### 2.2 明确未做

- 领导班子列表页批量拆分成多人物记录
- 复杂多块模板适配
- 分工字段抽取
- 简历段落抽取
- 任命公告列表页模板

## 3. 模板口径

当前首版模板识别的是这种轻量形态：

- 标题中含有机构尾段
  - 例如 `汤飞帆_领导之窗_宁波市人民政府`
- 正文中包含显式标签
  - `姓名：...`
  - `职务：...`

系统会据此提取：

- `person_name`
- `position`
- `organization_name`

并进一步生成：

- 一条最小 `tenure_fact`

## 4. 关键实现

### 4.1 后端

- `extract_terms` 现在在保留 `page_title` 的同时，尝试识别领导页模板
- 识别成功后会新增：
  - `person_name`
  - `position`
  - `organization_name`
- `extract_facts` 在标题模式和通用正文模式之间，新增领导页模板模式
- 若领导页模板成立，则直接落一条最小任职事实

### 4.2 不改动的边界

- 没有新增 migration
- 没有新增前端页面
- 没有新增新任务类型
- 没有新增复杂模板配置系统

## 5. 验证

已通过：

- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_terms_creates_leader_profile_terms_from_official_leader_page`
- `python -m unittest backend.tests.test_admin_audit_api.AdminAuditApiTestCase.test_enqueue_extract_facts_creates_tenure_fact_from_leader_profile_template`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

备注：

- 前端构建仍有非阻塞 chunk size warning
- 当前不影响交付

## 6. 结论

“集中数据源策略”这条线已经不只是文档判断，而是进入了首个代码化模板阶段。

当前已经可以说：

- 没有统一总库并不阻塞实现
- 官方领导页 / 班子页这类半集中来源，已经有了第一条真实接入模板

下一步最自然的延伸是：

- `官方任免公告列表页` 集中抓取模板
- 领导页模板下的分工字段与简历段落抽取增强
