import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Space, Table, Tag, Typography } from "antd";

import { listTimelineResults } from "../lib/api";
import type { TimelineResult } from "../types/workspace";

type TimelineResultFilterValues = {
  sampleId?: string;
  subjectName?: string;
};

export function TimelineResultsPage() {
  const [form] = Form.useForm<TimelineResultFilterValues>();
  const [filters, setFilters] = useState<TimelineResultFilterValues>({
    sampleId: "ZJ-M-02",
  });

  const { data, isLoading, error } = useQuery({
    queryKey: ["timeline-results", filters],
    queryFn: () => listTimelineResults(filters),
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>时间线结果页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先接入样本中的时间切片结果，只读验证时间线结果层已经能落库、读取并展示。
        </Typography.Paragraph>
      </div>

      {error ? (
        <Alert
          type="error"
          showIcon
          message="时间线结果加载失败"
          description={error instanceof Error ? error.message : "unknown error"}
        />
      ) : null}

      <Card title="过滤条件">
        <Form
          form={form}
          layout="inline"
          initialValues={filters}
          onFinish={(values) => setFilters(values)}
        >
          <Form.Item label="样本 ID" name="sampleId">
            <Input placeholder="例如：ZJ-M-02" allowClear />
          </Form.Item>
          <Form.Item label="人物名" name="subjectName">
            <Input placeholder="例如：刘捷" allowClear />
          </Form.Item>
          <Button type="primary" htmlType="submit">
            查询
          </Button>
        </Form>
      </Card>

      <Card title="时间线结果列表">
        <Table<TimelineResult>
          rowKey="id"
          loading={isLoading}
          dataSource={data ?? []}
          pagination={false}
          columns={[
            { title: "样本", dataIndex: "sample_id", width: 120 },
            { title: "人物", dataIndex: "subject_name" },
            { title: "事件类型", dataIndex: "event_type", width: 180 },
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
    </Space>
  );
}
