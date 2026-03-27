import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, message, Space, Table, Tag, Typography } from "antd";

import { batchUpdateAdminFactStatus, listTenureFacts } from "../lib/api";
import type { TenureFact } from "../types/workspace";

type FactFilterValues = {
  sampleId?: string;
  personName?: string;
  organizationName?: string;
  reason?: string;
};

export function FactReviewPage() {
  const [form] = Form.useForm<FactFilterValues>();
  const [filters, setFilters] = useState<FactFilterValues>({ sampleId: "ZJ-M-02" });
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const queryClient = useQueryClient();

  const factsQuery = useQuery({
    queryKey: ["admin-fact-review", filters],
    queryFn: () => listTenureFacts(filters),
  });

  const batchMutation = useMutation({
    mutationFn: (status: string) =>
      batchUpdateAdminFactStatus({
        ids: selectedIds,
        status,
        reason: form.getFieldValue("reason") ?? null,
      }),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["admin-fact-review"] });
      void queryClient.invalidateQueries({ queryKey: ["tenure-facts"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      setSelectedIds([]);
      void message.success(
        `批量标记事实状态完成：matched=${summary.matched} updated=${summary.updated}`,
      );
    },
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>事实审核页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先提供任职事实的最小批量改状态能力，并把动作落到变更集和审计日志。
        </Typography.Paragraph>
      </div>

      {factsQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="任职事实加载失败"
          description={factsQuery.error instanceof Error ? factsQuery.error.message : "unknown error"}
        />
      ) : null}

      {batchMutation.error ? (
        <Alert
          type="error"
          showIcon
          message="批量标记事实状态失败"
          description={batchMutation.error instanceof Error ? batchMutation.error.message : "unknown error"}
        />
      ) : null}

      <Card title="过滤与批量标记事实状态">
        <Form
          form={form}
          layout="vertical"
          initialValues={filters}
          onFinish={(values) =>
            setFilters({
              sampleId: values.sampleId,
              personName: values.personName,
              organizationName: values.organizationName,
              reason: values.reason,
            })
          }
        >
          <Space wrap align="start">
            <Form.Item label="样本 ID" name="sampleId">
              <Input placeholder="例如：ZJ-M-02" allowClear style={{ width: 160 }} />
            </Form.Item>
            <Form.Item label="人物名" name="personName">
              <Input placeholder="例如：刘捷" allowClear style={{ width: 180 }} />
            </Form.Item>
            <Form.Item label="机构名" name="organizationName">
              <Input placeholder="例如：浙江省人民政府" allowClear style={{ width: 220 }} />
            </Form.Item>
            <Form.Item label="原因" name="reason">
              <Input placeholder="例如：事实批量确认" allowClear style={{ width: 220 }} />
            </Form.Item>
          </Space>

          <Space wrap>
            <Button type="primary" htmlType="submit">
              查询
            </Button>
            <Button
              disabled={selectedIds.length === 0}
              loading={batchMutation.isPending}
              onClick={() => batchMutation.mutate("confirmed")}
            >
              批量标记事实状态为 confirmed
            </Button>
            <Button
              danger
              disabled={selectedIds.length === 0}
              loading={batchMutation.isPending}
              onClick={() => batchMutation.mutate("rejected")}
            >
              批量标记事实状态为 rejected
            </Button>
          </Space>
        </Form>
      </Card>

      <Card title="任职事实列表">
        <Table<TenureFact>
          rowKey="id"
          loading={factsQuery.isLoading}
          dataSource={factsQuery.data ?? []}
          pagination={false}
          rowSelection={{
            selectedRowKeys: selectedIds,
            onChange: (keys) => setSelectedIds(keys.map((value) => Number(value))),
          }}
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
          ]}
        />
      </Card>
    </Space>
  );
}
