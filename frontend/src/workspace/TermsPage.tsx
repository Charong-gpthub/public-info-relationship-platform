import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Space, Table, Tag, Typography } from "antd";

import { listTerms } from "../lib/api";
import type { StandardTerm } from "../types/workspace";

type TermFilterValues = {
  sampleId?: string;
  termType?: string;
};

export function TermsPage() {
  const [form] = Form.useForm<TermFilterValues>();
  const [filters, setFilters] = useState<TermFilterValues>({ sampleId: "ZJ-M-01" });

  const { data, isLoading, error } = useQuery({
    queryKey: ["terms", filters],
    queryFn: () => listTerms(filters),
  });

  const items = data ?? [];

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>标准项页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先接入样本导入后的标准项只读列表，验证样本基础数据已经进入工作台。
        </Typography.Paragraph>
      </div>

      {error ? (
        <Alert
          type="error"
          showIcon
          message="标准项加载失败"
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
            <Input placeholder="例如：ZJ-M-01" allowClear />
          </Form.Item>
          <Form.Item label="标准项类型" name="termType">
            <Input placeholder="例如：position" allowClear />
          </Form.Item>
          <Button type="primary" htmlType="submit">
            查询
          </Button>
        </Form>
      </Card>

      <Card title="标准项列表">
        <Table<StandardTerm>
          rowKey="id"
          loading={isLoading}
          dataSource={items}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "样本", dataIndex: "sample_id", width: 120 },
            {
              title: "类型",
              dataIndex: "term_type",
              render: (value: string) => <Tag color="geekblue">{value}</Tag>,
            },
            { title: "标准值", dataIndex: "canonical_name" },
            { title: "原始值", dataIndex: "raw_name" },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => <Tag color="green">{value}</Tag>,
            },
          ]}
        />
      </Card>
    </Space>
  );
}
