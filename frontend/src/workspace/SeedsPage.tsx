import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Select, Space, Table, Tag, Typography } from "antd";
import { useState } from "react";
import { Link } from "react-router-dom";

import { createSeed, listProjects, listSeeds, updateSeed } from "../lib/api";
import type { SeedPayload, SeedTarget } from "../types/workspace";

export function SeedsPage() {
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>(undefined);
  const [form] = Form.useForm<SeedPayload>();
  const queryClient = useQueryClient();

  const projectsQuery = useQuery({
    queryKey: ["projects"],
    queryFn: listProjects,
  });

  const seedsQuery = useQuery({
    queryKey: ["seeds", selectedProjectId ?? "all"],
    queryFn: () => listSeeds(selectedProjectId),
  });

  const createMutation = useMutation({
    mutationFn: createSeed,
    onSuccess: () => {
      form.resetFields();
      void queryClient.invalidateQueries({ queryKey: ["seeds"] });
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Partial<SeedPayload> }) =>
      updateSeed(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["seeds"] });
    },
  });

  const projectOptions = (projectsQuery.data ?? []).map((project) => ({
    value: project.id,
    label: `${project.name} (#${project.id})`,
  }));

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>种子页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先支持按项目过滤种子、创建种子和轻量修改状态。
        </Typography.Paragraph>
      </div>

      {seedsQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="种子加载失败"
          description={seedsQuery.error instanceof Error ? seedsQuery.error.message : "unknown error"}
        />
      ) : null}

      <Card title="筛选项目">
        <Select
          allowClear
          style={{ width: 420 }}
          placeholder="选择一个项目后只看该项目下的种子"
          options={projectOptions}
          value={selectedProjectId}
          onChange={(value) => setSelectedProjectId(value)}
        />
      </Card>

      <Card title="新建种子">
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            target_type: "person",
            level: "department_bureau",
            status: "active",
            project_id: selectedProjectId,
          }}
          onFinish={(values) => createMutation.mutate(values)}
        >
          <Form.Item label="所属项目" name="project_id" rules={[{ required: true }]}>
            <Select options={projectOptions} />
          </Form.Item>
          <Form.Item label="对象类型" name="target_type" rules={[{ required: true }]}>
            <Select
              options={[
                { value: "person", label: "person" },
                { value: "organization", label: "organization" },
              ]}
            />
          </Form.Item>
          <Form.Item label="显示名称" name="display_name" rules={[{ required: true }]}>
            <Input placeholder="例如：测试种子人物" />
          </Form.Item>
          <Form.Item label="层级" name="level" rules={[{ required: true }]}>
            <Select
              options={[
                { value: "province_department", label: "province_department" },
                { value: "department_bureau", label: "department_bureau" },
              ]}
            />
          </Form.Item>
          <Form.Item label="状态" name="status" rules={[{ required: true }]}>
            <Select
              options={[
                { value: "active", label: "active" },
                { value: "paused", label: "paused" },
              ]}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={createMutation.isPending}>
            新建种子
          </Button>
        </Form>
      </Card>

      <Card title="种子列表">
        <Table<SeedTarget>
          rowKey="id"
          loading={seedsQuery.isLoading}
          dataSource={seedsQuery.data ?? []}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "名称", dataIndex: "display_name" },
            { title: "项目", dataIndex: "project_id", width: 96 },
            { title: "类型", dataIndex: "target_type", width: 120 },
            { title: "层级", dataIndex: "level", width: 180 },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => <Tag color={value === "active" ? "green" : "orange"}>{value}</Tag>,
            },
            {
              title: "待重算",
              dataIndex: "needs_recompute",
              width: 100,
              render: (value: boolean) => (
                <Tag color={value ? "volcano" : "default"}>{value ? "yes" : "no"}</Tag>
              ),
            },
            {
              title: "操作",
              key: "actions",
              render: (_, record) => (
                <Space>
                  <Button size="small">
                    <Link to={`/workspace/persons/${record.id}`}>查看人物</Link>
                  </Button>
                  <Button
                    size="small"
                    loading={updateMutation.isPending}
                    onClick={() =>
                      updateMutation.mutate({
                        id: record.id,
                        payload: {
                          display_name: `${record.display_name}（已更新）`,
                          status: record.status === "active" ? "paused" : "active",
                        },
                      })
                    }
                  >
                    快速修改
                  </Button>
                </Space>
              ),
            },
          ]}
        />
      </Card>
    </Space>
  );
}
