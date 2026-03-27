import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, message, Select, Space, Table, Tag, Typography } from "antd";

import { batchUpdateAdminRelationStatus, listRelations } from "../lib/api";
import type { RelationResult } from "../types/workspace";

type RelationFilterValues = {
  sampleId?: string;
  relationType?: string;
  personName?: string;
  reason?: string;
};

export function RelationReviewPage() {
  const [form] = Form.useForm<RelationFilterValues>();
  const [filters, setFilters] = useState<RelationFilterValues>({ sampleId: "ZJ-M-02" });
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const queryClient = useQueryClient();

  const relationsQuery = useQuery({
    queryKey: ["admin-relation-review", filters],
    queryFn: () => listRelations(filters),
  });

  const batchMutation = useMutation({
    mutationFn: (status: string) =>
      batchUpdateAdminRelationStatus({
        ids: selectedIds,
        status,
        reason: form.getFieldValue("reason") ?? null,
      }),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["admin-relation-review"] });
      void queryClient.invalidateQueries({ queryKey: ["relations"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      setSelectedIds([]);
      void message.success(
        `批量标记状态完成：matched=${summary.matched} updated=${summary.updated}`,
      );
    },
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>关系审核页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先提供关系结果的最小批量改状态能力，并把动作落到变更集和审计日志。
        </Typography.Paragraph>
      </div>

      {relationsQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="关系结果加载失败"
          description={
            relationsQuery.error instanceof Error ? relationsQuery.error.message : "unknown error"
          }
        />
      ) : null}

      {batchMutation.error ? (
        <Alert
          type="error"
          showIcon
          message="批量标记状态失败"
          description={
            batchMutation.error instanceof Error ? batchMutation.error.message : "unknown error"
          }
        />
      ) : null}

      <Card title="过滤与批量标记状态">
        <Form
          form={form}
          layout="vertical"
          initialValues={filters}
          onFinish={(values) =>
            setFilters({
              sampleId: values.sampleId,
              relationType: values.relationType,
              personName: values.personName,
              reason: values.reason,
            })
          }
        >
          <Space wrap align="start">
            <Form.Item label="样本 ID" name="sampleId">
              <Input placeholder="例如：ZJ-M-02" allowClear style={{ width: 160 }} />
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
              <Input placeholder="例如：刘捷" allowClear style={{ width: 180 }} />
            </Form.Item>
            <Form.Item label="原因" name="reason">
              <Input placeholder="例如：批量核对退回" allowClear style={{ width: 220 }} />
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
              批量标记状态为 confirmed
            </Button>
            <Button
              danger
              disabled={selectedIds.length === 0}
              loading={batchMutation.isPending}
              onClick={() => batchMutation.mutate("rejected")}
            >
              批量标记状态为 rejected
            </Button>
          </Space>
        </Form>
      </Card>

      <Card title="关系结果列表">
        <Table<RelationResult>
          rowKey="id"
          loading={relationsQuery.isLoading}
          dataSource={relationsQuery.data ?? []}
          pagination={false}
          rowSelection={{
            selectedRowKeys: selectedIds,
            onChange: (keys) => setSelectedIds(keys.map((value) => Number(value))),
          }}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "样本", dataIndex: "sample_id", width: 120 },
            { title: "关系类型", dataIndex: "relation_type", width: 180 },
            { title: "主体", dataIndex: "source_name" },
            { title: "客体", dataIndex: "target_name" },
            {
              title: "状态",
              dataIndex: "status",
              width: 140,
              render: (value: string) => (
                <Tag color={value === "confirmed" ? "green" : value === "rejected" ? "red" : "orange"}>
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
