import { useQuery } from "@tanstack/react-query";
import { Alert, Card, Descriptions, List, Space, Table, Tag, Typography } from "antd";
import { useParams } from "react-router-dom";

import { getPersonWorkspace } from "../lib/api";
import type {
  EvidenceSource,
  RelationResult,
  SourceSnapshot,
  TenureFact,
  TimelineItem,
  TimelineResult,
} from "../types/workspace";

function renderEvidenceSources(sources: EvidenceSource[]) {
  if (!sources.length) {
    return "-";
  }

  return (
    <Space wrap>
      {sources.map((source) => (
        <Typography.Link
          key={`${source.source_ref}-${source.source_url}`}
          href={source.source_url}
          target="_blank"
          rel="noreferrer"
        >
          {source.source_ref}
        </Typography.Link>
      ))}
    </Space>
  );
}

export function PersonPage() {
  const params = useParams<{ seedId: string }>();
  const seedId = Number(params.seedId);

  const { data, isLoading, error } = useQuery({
    queryKey: ["person-workspace", seedId],
    queryFn: () => getPersonWorkspace(seedId),
    enabled: Number.isFinite(seedId) && seedId > 0,
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>人物页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先展示基础信息、任职事实、来源列表和标准项摘要，作为最小研究落点。
        </Typography.Paragraph>
      </div>

      {error ? (
        <Alert
          type="error"
          showIcon
          message="人物聚合加载失败"
          description={error instanceof Error ? error.message : "unknown error"}
        />
      ) : null}

      {!seedId || Number.isNaN(seedId) ? (
        <Alert type="warning" showIcon message="缺少有效 seedId" />
      ) : null}

      <Card title="基础信息" loading={isLoading}>
        {data ? (
          <Descriptions bordered column={1} size="small">
            <Descriptions.Item label="Seed ID">{data.seed.id}</Descriptions.Item>
            <Descriptions.Item label="样本 ID">{data.seed.sample_id ?? "-"}</Descriptions.Item>
            <Descriptions.Item label="种子名称">{data.seed.display_name}</Descriptions.Item>
            <Descriptions.Item label="层级">{data.seed.level}</Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={data.seed.status === "active" ? "green" : "orange"}>{data.seed.status}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="人物名称">{data.person?.display_name ?? "-"}</Descriptions.Item>
            <Descriptions.Item label="人物外部键">
              {data.person?.external_key ?? "-"}
            </Descriptions.Item>
          </Descriptions>
        ) : null}
      </Card>

      <Card title="任职事实" loading={isLoading}>
        <Table<TenureFact>
          rowKey="id"
          pagination={false}
          dataSource={data?.tenure_facts ?? []}
          columns={[
            { title: "机构", dataIndex: "organization_name" },
            { title: "职务", dataIndex: "position_name" },
            { title: "开始日期", dataIndex: "start_date", render: (value: string | null) => value ?? "-" },
            { title: "结束日期", dataIndex: "end_date", render: (value: string | null) => value ?? "-" },
            {
              title: "时间粒度",
              dataIndex: "date_granularity",
              render: (value: string) => <Tag color="purple">{value}</Tag>,
            },
            { title: "时间原文", dataIndex: "time_text_raw" },
            {
              title: "证据来源",
              dataIndex: "evidence_sources",
              render: renderEvidenceSources,
            },
          ]}
        />
      </Card>

      <Card title="基础时间线" loading={isLoading}>
        <Table<TimelineItem>
          rowKey={(record, index) =>
            `${record.position_name ?? "unknown"}-${record.organization_name ?? "unknown"}-${index ?? 0}`
          }
          pagination={false}
          dataSource={data?.timeline_items ?? []}
          columns={[
            { title: "职务", dataIndex: "position_name" },
            { title: "机构", dataIndex: "organization_name" },
            { title: "开始日期", dataIndex: "start_date", render: (value: string | null) => value ?? "-" },
            { title: "结束日期", dataIndex: "end_date", render: (value: string | null) => value ?? "至今 / 未披露" },
            {
              title: "时间粒度",
              dataIndex: "date_granularity",
              render: (value: string) => <Tag color="blue">{value}</Tag>,
            },
            { title: "时间原文", dataIndex: "time_text_raw" },
            {
              title: "证据来源",
              dataIndex: "evidence_sources",
              render: renderEvidenceSources,
            },
          ]}
        />
      </Card>

      <Card title="关系结果" loading={isLoading}>
        <Table<RelationResult>
          rowKey="id"
          pagination={false}
          dataSource={data?.relations ?? []}
          columns={[
            { title: "关系类型", dataIndex: "relation_type" },
            {
              title: "方向",
              dataIndex: "direction",
              render: (value: string | undefined) => value ?? "-",
            },
            { title: "关联人物", dataIndex: "counterpart_name" },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => (
                <Tag color={value === "confirmed" ? "green" : "orange"}>{value}</Tag>
              ),
            },
            {
              title: "生效开始",
              dataIndex: "effective_start_date",
              render: (value: string | null) => value ?? "-",
            },
            {
              title: "生效结束",
              dataIndex: "effective_end_date",
              render: (value: string | null) => value ?? "-",
            },
          ]}
        />
      </Card>

      <Card title="时间线结果" loading={isLoading}>
        <Table<TimelineResult>
          rowKey="id"
          pagination={false}
          dataSource={data?.timeline_results ?? []}
          columns={[
            { title: "事件类型", dataIndex: "event_type" },
            { title: "机构", dataIndex: "organization_name" },
            { title: "职务", dataIndex: "position_name" },
            {
              title: "事件日期",
              dataIndex: "event_date",
              render: (value: string | null) => value ?? "-",
            },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => (
                <Tag color={value === "confirmed" ? "green" : "orange"}>{value}</Tag>
              ),
            },
          ]}
        />
      </Card>

      <Card title="来源列表" loading={isLoading}>
        <Table<SourceSnapshot>
          rowKey="id"
          pagination={false}
          dataSource={data?.sources ?? []}
          columns={[
            { title: "URL", dataIndex: "source_url" },
            { title: "发布时间", dataIndex: "published_at", render: (value: string | null) => value ?? "-" },
            { title: "抓取时间", dataIndex: "captured_at", render: (value: string | null) => value ?? "-" },
            { title: "状态", dataIndex: "status", render: (value: string) => <Tag>{value}</Tag> },
            { title: "本地路径", dataIndex: "storage_path", render: (value: string | null) => value ?? "-" },
          ]}
        />
      </Card>

      <Card title="标准项摘要" loading={isLoading}>
        <Space size="large" align="start">
          <div>
            <Typography.Title level={5}>职位类</Typography.Title>
            <List
              size="small"
              dataSource={data?.term_summary.position_terms ?? []}
              renderItem={(item) => <List.Item>{item}</List.Item>}
            />
          </div>
          <div>
            <Typography.Title level={5}>机构类</Typography.Title>
            <List
              size="small"
              dataSource={data?.term_summary.organization_terms ?? []}
              renderItem={(item) => <List.Item>{item}</List.Item>}
            />
          </div>
        </Space>
      </Card>
    </Space>
  );
}
