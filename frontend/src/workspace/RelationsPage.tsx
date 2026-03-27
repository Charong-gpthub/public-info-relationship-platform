import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Select, Space, Table, Tag, Typography } from "antd";

import { listRelations } from "../lib/api";
import type { RelationResult } from "../types/workspace";

type RelationFilterValues = {
  sampleId?: string;
  relationType?: string;
  personName?: string;
};

export function RelationsPage() {
  const [form] = Form.useForm<RelationFilterValues>();
  const [filters, setFilters] = useState<RelationFilterValues>({ sampleId: "ZJ-M-02" });

  const { data, isLoading, error } = useQuery({
    queryKey: ["relations", filters],
    queryFn: () => listRelations(filters),
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>关系页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先接入关系结果只读列表，验证结果层已经能落库、读取并在前台展示。
        </Typography.Paragraph>
      </div>

      {error ? (
        <Alert
          type="error"
          showIcon
          message="关系结果加载失败"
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
          <Form.Item label="关系类型" name="relationType">
            <Select
              allowClear
              style={{ width: 220 }}
              options={[
                { value: "same_leadership_team", label: "same_leadership_team" },
                { value: "formal_hierarchy", label: "formal_hierarchy" },
                { value: "working_proximity", label: "working_proximity" },
              ]}
            />
          </Form.Item>
          <Form.Item label="人物名" name="personName">
            <Input placeholder="例如：刘捷" allowClear />
          </Form.Item>
          <Button type="primary" htmlType="submit">
            查询
          </Button>
        </Form>
      </Card>

      <Card title="关系结果列表">
        <Table<RelationResult>
          rowKey="id"
          loading={isLoading}
          pagination={false}
          dataSource={data ?? []}
          columns={[
            { title: "样本", dataIndex: "sample_id", width: 120 },
            { title: "关系类型", dataIndex: "relation_type", width: 180 },
            { title: "主体", dataIndex: "source_name" },
            { title: "客体", dataIndex: "target_name" },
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
    </Space>
  );
}
