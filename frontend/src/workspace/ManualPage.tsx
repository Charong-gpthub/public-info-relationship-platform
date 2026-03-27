import { Alert, Card, List, Space, Table, Typography } from "antd";

type ManualRow = {
  key: string;
  need: string;
  path: string;
  action: string;
};

const commonPaths: ManualRow[] = [
  {
    key: "project",
    need: "新建研究项目",
    path: "/workspace/projects",
    action: "填写项目名称、标识和状态，然后点击“新建项目”",
  },
  {
    key: "seed",
    need: "新增研究种子",
    path: "/workspace/seeds",
    action: "先选项目，再填写对象类型、名称、层级和状态",
  },
  {
    key: "source",
    need: "登记公开来源",
    path: "/workspace/sources",
    action: "按种子新增来源 URL，并在来源列表中继续加入抓取或抽取队列",
  },
  {
    key: "term",
    need: "查看标准项结果",
    path: "/workspace/terms",
    action: "按样本 ID 或标准项类型过滤查看抽取结果",
  },
  {
    key: "fact",
    need: "查看任职事实",
    path: "/workspace/facts",
    action: "按样本、人物名、机构名过滤查看任职事实",
  },
  {
    key: "person",
    need: "查看人物研究页",
    path: "/workspace/persons/:seedId",
    action: "从种子页点击“查看人物”进入，查看事实、时间线、关系和来源",
  },
  {
    key: "relation",
    need: "查看关系结果",
    path: "/workspace/relations",
    action: "按样本、关系类型、人物名过滤查看",
  },
  {
    key: "timeline",
    need: "查看时间线结果",
    path: "/workspace/timeline-results",
    action: "按样本、人物名过滤查看时间线结果",
  },
  {
    key: "task",
    need: "执行待处理任务",
    path: "/admin/tasks",
    action: "点击“执行待处理任务”推进抓取、抽取、生成和重算",
  },
  {
    key: "review",
    need: "做批量审核",
    path: "/admin/term-reviews / /admin/fact-reviews / /admin/relation-reviews",
    action: "查询、勾选记录后批量标记为 confirmed 或 rejected",
  },
];

export function ManualPage() {
  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>使用说明页</Typography.Title>
        <Typography.Paragraph type="secondary">
          这是前端内置的快速操作手册。完整文档见项目中的
          `docs/user-manual-v1.md`，这里提供最常用需求的入口路径和动作说明。
        </Typography.Paragraph>
      </div>

      <Alert
        type="info"
        showIcon
        message="推荐起步顺序"
        description="项目页 -> 种子页 -> 来源页 -> 后台任务页 -> 标准项页 / 事实页 -> 人物页 -> 关系页 / 时间线结果页 -> 后台审核页"
      />

      <Card title="常见需求与操作路径">
        <Table<ManualRow>
          rowKey="key"
          pagination={false}
          dataSource={commonPaths}
          columns={[
            { title: "需求", dataIndex: "need", width: 180 },
            { title: "页面路径", dataIndex: "path", width: 320 },
            { title: "主要动作", dataIndex: "action" },
          ]}
        />
      </Card>

      <Card title="关键提示">
        <List
          dataSource={[
            "来源录入后，通常要先加入抓取队列，再执行标准项抽取和事实抽取。",
            "人物页是当前最完整的研究落点，适合集中查看事实、时间线、关系、来源和标准项摘要。",
            "后台任务页负责推进待处理任务；变更集页和审计日志页负责核查留痕。",
            "批量审核当前支持标准项、事实和关系结果三类对象。",
          ]}
          renderItem={(item) => <List.Item>{item}</List.Item>}
        />
      </Card>
    </Space>
  );
}
