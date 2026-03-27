import { Alert, Button, Card, List, Space, Typography } from "antd";
import { ChangeSetsPage } from "../admin/ChangeSetsPage";
import { FactReviewPage } from "../admin/FactReviewPage";
import { RelationReviewPage } from "../admin/RelationReviewPage";
import { ReviewLogsPage } from "../admin/ReviewLogsPage";
import { TasksPage } from "../admin/TasksPage";
import { TermReviewPage } from "../admin/TermReviewPage";
import { FactsPage } from "../workspace/FactsPage";
import { ManualPage } from "../workspace/ManualPage";
import { PersonPage } from "../workspace/PersonPage";
import { ProjectsPage } from "../workspace/ProjectsPage";
import { RelationsPage } from "../workspace/RelationsPage";
import { SeedsPage } from "../workspace/SeedsPage";
import { SourcesPage } from "../workspace/SourcesPage";
import { TermsPage } from "../workspace/TermsPage";
import { TimelineResultsPage } from "../workspace/TimelineResultsPage";
import type { ReactNode } from "react";
import { Link } from "react-router-dom";

type AppRoute = {
  path: string;
  element: ReactNode;
};

function PageFrame(props: { title: string; summary: string; items: string[] }) {
  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2} style={{ marginBottom: 8 }}>
          {props.title}
        </Typography.Title>
        <Typography.Paragraph type="secondary">{props.summary}</Typography.Paragraph>
      </div>
      <Alert
        type="info"
        showIcon
        message="当前是骨架阶段"
        description="页面先服务最小主链路，真实抓取、抽取和规则会在后续切片中逐步接入。"
      />
      <Card>
        <List
          dataSource={props.items}
          renderItem={(item) => <List.Item>{item}</List.Item>}
        />
      </Card>
    </Space>
  );
}

function HomePage() {
  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <PageFrame
        title="项目首页"
        summary="当前骨架优先服务浙江首批样本、项目与种子主链路，以及前后台双域导航。"
        items={["项目总览", "最近任务状态", "启动冻结摘要入口", "使用说明入口"]}
      />
      <Card title="快速入口">
        <Space wrap>
          <Button type="primary">
            <Link to="/workspace/manual">查看使用说明</Link>
          </Button>
          <Button>
            <Link to="/workspace/projects">进入研究工作台</Link>
          </Button>
          <Button>
            <Link to="/admin/tasks">进入后台任务页</Link>
          </Button>
        </Space>
      </Card>
    </Space>
  );
}

export const routes: AppRoute[] = [
  {
    path: "/",
    element: <HomePage />,
  },
  {
    path: "/workspace/manual",
    element: <ManualPage />,
  },
  {
    path: "/workspace/projects",
    element: <ProjectsPage />,
  },
  {
    path: "/workspace/seeds",
    element: <SeedsPage />,
  },
  {
    path: "/workspace/sources",
    element: <SourcesPage />,
  },
  {
    path: "/workspace/terms",
    element: <TermsPage />,
  },
  {
    path: "/workspace/facts",
    element: <FactsPage />,
  },
  {
    path: "/workspace/relations",
    element: <RelationsPage />,
  },
  {
    path: "/workspace/timeline-results",
    element: <TimelineResultsPage />,
  },
  {
    path: "/workspace/persons/:seedId",
    element: <PersonPage />,
  },
  {
    path: "/admin/tasks",
    element: <TasksPage />,
  },
  {
    path: "/admin/change-sets",
    element: <ChangeSetsPage />,
  },
  {
    path: "/admin/fact-reviews",
    element: <FactReviewPage />,
  },
  {
    path: "/admin/term-reviews",
    element: <TermReviewPage />,
  },
  {
    path: "/admin/relation-reviews",
    element: <RelationReviewPage />,
  },
  {
    path: "/admin/review-logs",
    element: <ReviewLogsPage />,
  },
];
