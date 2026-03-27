import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Select, Space, Table, Tag, Typography } from "antd";

import { createProject, listProjects, updateProject } from "../lib/api";
import type { Project } from "../types/workspace";

type ProjectFormValues = {
  name: string;
  slug: string;
  status: string;
};

export function ProjectsPage() {
  const [form] = Form.useForm<ProjectFormValues>();
  const queryClient = useQueryClient();

  const { data, isLoading, error } = useQuery({
    queryKey: ["projects"],
    queryFn: listProjects,
  });

  const createMutation = useMutation({
    mutationFn: createProject,
    onSuccess: () => {
      form.resetFields();
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Partial<ProjectFormValues> }) =>
      updateProject(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });

  const items = data ?? [];

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>项目页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先打通项目对象的列表、新建和轻量修改。
        </Typography.Paragraph>
      </div>

      {error ? (
        <Alert
          type="error"
          showIcon
          message="项目加载失败"
          description={error instanceof Error ? error.message : "unknown error"}
        />
      ) : null}

      <Card title="新建项目">
        <Form
          form={form}
          layout="vertical"
          initialValues={{ status: "draft" }}
          onFinish={(values) => createMutation.mutate(values)}
        >
          <Form.Item label="项目名称" name="name" rules={[{ required: true }]}>
            <Input placeholder="例如：浙江省党政主样本 v0" />
          </Form.Item>
          <Form.Item label="项目标识" name="slug" rules={[{ required: true }]}>
            <Input placeholder="例如：zhejiang-party-gov-main-samples-v0" />
          </Form.Item>
          <Form.Item label="状态" name="status" rules={[{ required: true }]}>
            <Select
              options={[
                { value: "draft", label: "draft" },
                { value: "active", label: "active" },
                { value: "paused", label: "paused" },
              ]}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={createMutation.isPending}>
            新建项目
          </Button>
        </Form>
      </Card>

      <Card title="项目列表">
        <Table<Project>
          rowKey="id"
          loading={isLoading}
          dataSource={items}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "名称", dataIndex: "name" },
            { title: "标识", dataIndex: "slug" },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => <Tag color="blue">{value}</Tag>,
            },
            {
              title: "操作",
              key: "actions",
              render: (_, record) => (
                <Space>
                  <Button
                    size="small"
                    onClick={() =>
                      updateMutation.mutate({
                        id: record.id,
                        payload: {
                          name: `${record.name}（已更新）`,
                          status: record.status === "active" ? "paused" : "active",
                        },
                      })
                    }
                    loading={updateMutation.isPending}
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

