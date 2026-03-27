import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Space, Table, Tag, Typography } from "antd";

import { listTenureFacts } from "../lib/api";
import type { TenureFact } from "../types/workspace";

type FactFilterValues = {
  sampleId?: string;
  personName?: string;
  organizationName?: string;
};

export function FactsPage() {
  const [form] = Form.useForm<FactFilterValues>();
  const [filters, setFilters] = useState<FactFilterValues>({ sampleId: "ZJ-M-01" });

  const { data, isLoading, error } = useQuery({
    queryKey: ["tenure-facts", filters],
    queryFn: () => listTenureFacts(filters),
  });

  const items = data ?? [];

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>事实页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先接入任职事实只读列表，验证样本导入后的事实层已经能在前台查看。
        </Typography.Paragraph>
      </div>

      {error ? (
        <Alert
          type="error"
          showIcon
          message="任职事实加载失败"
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
          <Form.Item label="人物名" name="personName">
            <Input placeholder="例如：刘捷" allowClear />
          </Form.Item>
          <Form.Item label="机构名" name="organizationName">
            <Input placeholder="例如：浙江省人民政府" allowClear />
          </Form.Item>
          <Button type="primary" htmlType="submit">
            查询
          </Button>
        </Form>
      </Card>

      <Card title="任职事实列表">
        <Table<TenureFact>
          rowKey="id"
          loading={isLoading}
          dataSource={items}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "样本", dataIndex: "sample_id", width: 120 },
            { title: "人物", dataIndex: "person_name" },
            { title: "机构", dataIndex: "organization_name" },
            { title: "职务", dataIndex: "position_name" },
            {
              title: "状态",
              dataIndex: "status",
              width: 140,
              render: (value: string) => (
                <Tag color={value === "confirmed" ? "green" : value === "rejected" ? "red" : "blue"}>
                  {value}
                </Tag>
              ),
            },
            {
              title: "时间粒度",
              dataIndex: "date_granularity",
              render: (value: string) => <Tag color="purple">{value}</Tag>,
            },
            { title: "时间原文", dataIndex: "time_text_raw" },
          ]}
        />
      </Card>
    </Space>
  );
}
