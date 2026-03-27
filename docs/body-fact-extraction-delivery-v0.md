# 正文回退事实抽取交付说明 v0

统计日期：`2026-03-22`

## 本轮目标

- 在标题模式之外，为 `extract_facts` 增加一个最小正文回退路径
- 当页面标题过于泛化时，仍能从正文句子中抽取一条任职事实
- 尽量补出精确日期和更可用的 `time_text_raw`

## 本轮实现

### 1. 抽取策略

- 继续优先尝试标题模式
- 当标题不命中时：
  - 从已抓取 HTML 中抽纯文本
  - 在正文句子里匹配最小任职模式
  - 识别：
    - 人物
    - 机构
    - 职务
    - 中文日期

### 2. 当前支持的正文模式

- `2026年3月20日，刘捷任浙江省人民政府省长。`

当前会写入：

- `start_date`
- `date_granularity=day`
- `time_text_raw=匹配到的正文句子`
- `status=extracted`

### 3. 关键代码

- `backend/services/admin.py`
  - `_extract_html_text`
  - `_parse_cn_date`
  - `_extract_body_tenure`
  - `_execute_extract_facts_task`
- `backend/tests/test_admin_audit_api.py`
  - `test_enqueue_extract_facts_uses_body_text_when_title_is_generic`

## 验证结果

- 新增正文回退测试通过
- 原有标题模式事实抽取测试通过
- `python -m unittest discover -s backend/tests -p "test_*.py"` 通过
- `node frontend/tests/workspace-pages-smoke.test.mjs` 通过
- `pnpm typecheck` 通过
- `pnpm build` 通过

## 当前边界

- 仍是最小规则，不是通用正文抽取器
- 仍未进入 `claim` 层
- 仍未做多句冲突消解
- 仍未支持教育事实、事件事实正文抽取

## 结果

- `extract_facts` 现在不再只依赖标题
- 对“标题泛化、正文明确”的官方页面，系统已经能抽出一条可用任职事实
