import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, message, Select, Space, Table, Tag, Typography } from "antd";

import { batchUpdateAdminTermStatus, listTerms } from "../lib/api";
import type { StandardTerm } from "../types/workspace";

type TermFilterValues = {
  sampleId?: string;
  termType?: string;
  reason?: string;
};

export function TermReviewPage() {
  const [form] = Form.useForm<TermFilterValues>();
  const [filters, setFilters] = useState<TermFilterValues>({ sampleId: "ZJ-M-02" });
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const queryClient = useQueryClient();

  const termsQuery = useQuery({
    queryKey: ["admin-term-review", filters],
    queryFn: () => listTerms(filters),
  });

  const batchMutation = useMutation({
    mutationFn: (status: string) =>
      batchUpdateAdminTermStatus({
        ids: selectedIds,
        status,
        reason: form.getFieldValue("reason") ?? null,
      }),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["admin-term-review"] });
      void queryClient.invalidateQueries({ queryKey: ["terms"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      setSelectedIds([]);
      void message.success(
        `批量标记标准项状态完成：matched=${summary.matched} updated=${summary.updated}`,
      );
    },
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>标准项审核页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先提供标准项的最小批量改状态能力，并把动作落到变更集和审计日志。
        </Typography.Paragraph>
      </div>

      {termsQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="标准项加载失败"
          description={termsQuery.error instanceof Error ? termsQuery.error.message : "unknown error"}
        />
      ) : null}

      {batchMutation.error ? (
        <Alert
          type="error"
          showIcon
          message="批量标记标准项状态失败"
          description={batchMutation.error instanceof Error ? batchMutation.error.message : "unknown error"}
        />
      ) : null}

      <Card title="过滤与批量标记标准项状态">
        <Form
          form={form}
          layout="vertical"
          initialValues={filters}
          onFinish={(values) =>
            setFilters({
              sampleId: values.sampleId,
              termType: values.termType,
              reason: values.reason,
            })
          }
        >
          <Space wrap align="start">
            <Form.Item label="样本 ID" name="sampleId">
              <Input placeholder="例如：ZJ-M-02" allowClear style={{ width: 160 }} />
            </Form.Item>
            <Form.Item label="标准项类型" name="termType">
              <Select
                allowClear
                style={{ width: 220 }}
                options={[
                  { value: "position", label: "position" },
                  { value: "organization", label: "organization" },
                  { value: "page_title", label: "page_title" },
                ]}
              />
            </Form.Item>
            <Form.Item label="原因" name="reason">
              <Input placeholder="例如：标准项批量确认" allowClear style={{ width: 220 }} />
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
              批量标记标准项状态为 confirmed
            </Button>
            <Button
              danger
              disabled={selectedIds.length === 0}
              loading={batchMutation.isPending}
              onClick={() => batchMutation.mutate("rejected")}
            >
              批量标记标准项状态为 rejected
            </Button>
          </Space>
        </Form>
      </Card>

      <Card title="标准项列表">
        <Table<StandardTerm>
          rowKey="id"
          loading={termsQuery.isLoading}
          dataSource={termsQuery.data ?? []}
          pagination={false}
          rowSelection={{
            selectedRowKeys: selectedIds,
            onChange: (keys) => setSelectedIds(keys.map((value) => Number(value))),
          }}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "样本", dataIndex: "sample_id", width: 120 },
            { title: "类型", dataIndex: "term_type", width: 160 },
            { title: "标准值", dataIndex: "canonical_name" },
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
