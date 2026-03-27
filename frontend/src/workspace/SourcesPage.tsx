import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Form, Input, Select, Space, Table, Tag, Typography, message } from "antd";
import { useState } from "react";

import {
  createSource,
  enqueueAdminSourceCapture,
  enqueueAdminSourceExpandAnnouncementList,
  enqueueAdminSourceExtractFacts,
  enqueueAdminSourceExtractTerms,
  listProjects,
  listSeeds,
  listSources,
  updateSource,
} from "../lib/api";
import type { SourcePayload, SourceSnapshot } from "../types/workspace";

export function SourcesPage() {
  const [selectedProjectId, setSelectedProjectId] = useState<number | undefined>(undefined);
  const [selectedSeedId, setSelectedSeedId] = useState<number | undefined>(undefined);
  const [form] = Form.useForm<SourcePayload>();
  const queryClient = useQueryClient();

  const projectsQuery = useQuery({
    queryKey: ["projects"],
    queryFn: listProjects,
  });

  const seedsQuery = useQuery({
    queryKey: ["seeds", selectedProjectId ?? "all"],
    queryFn: () => listSeeds(selectedProjectId),
  });

  const sourcesQuery = useQuery({
    queryKey: ["sources", selectedSeedId ?? "all"],
    queryFn: () => listSources(selectedSeedId),
  });

  const createMutation = useMutation({
    mutationFn: createSource,
    onSuccess: () => {
      form.resetFields();
      void queryClient.invalidateQueries({ queryKey: ["sources"] });
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Partial<SourcePayload> }) =>
      updateSource(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["sources"] });
    },
  });
  const enqueueCaptureMutation = useMutation({
    mutationFn: (sourceId: number) => enqueueAdminSourceCapture(sourceId),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["sources"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-tasks"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      void message.success(`已加入抓取队列：task #${summary.task_id}`);
    },
  });
  const enqueueExtractTermsMutation = useMutation({
    mutationFn: (sourceId: number) => enqueueAdminSourceExtractTerms(sourceId),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["sources"] });
      void queryClient.invalidateQueries({ queryKey: ["terms"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-tasks"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      void message.success(`已加入标准项抽取队列：task #${summary.task_id}`);
    },
  });
  const enqueueExtractFactsMutation = useMutation({
    mutationFn: (sourceId: number) => enqueueAdminSourceExtractFacts(sourceId),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["sources"] });
      void queryClient.invalidateQueries({ queryKey: ["tenure-facts"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-tasks"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      void message.success(`已加入事实抽取队列：task #${summary.task_id}`);
    },
  });
  const enqueueAnnouncementListMutation = useMutation({
    mutationFn: (sourceId: number) => enqueueAdminSourceExpandAnnouncementList(sourceId),
    onSuccess: (summary) => {
      void queryClient.invalidateQueries({ queryKey: ["sources"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-tasks"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-change-sets"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-review-logs"] });
      void message.success(`已加入任免列表解析队列：task #${summary.task_id}`);
    },
  });

  const projectOptions = (projectsQuery.data ?? []).map((project) => ({
    value: project.id,
    label: `${project.name} (#${project.id})`,
  }));
  const seedOptions = (seedsQuery.data ?? []).map((seed) => ({
    value: seed.id,
    label: `${seed.display_name} (#${seed.id})`,
  }));

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>来源页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前支持按项目和种子筛选来源快照、新增记录和轻量修改状态。
        </Typography.Paragraph>
      </div>

      {sourcesQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="来源加载失败"
          description={sourcesQuery.error instanceof Error ? sourcesQuery.error.message : "unknown error"}
        />
      ) : null}

      <Card title="筛选来源">
        <Space wrap>
          <Select
            allowClear
            style={{ width: 320 }}
            placeholder="先按项目过滤"
            options={projectOptions}
            value={selectedProjectId}
            onChange={(value) => {
              setSelectedProjectId(value);
              setSelectedSeedId(undefined);
            }}
          />
          <Select
            allowClear
            style={{ width: 360 }}
            placeholder="再按种子过滤"
            options={seedOptions}
            value={selectedSeedId}
            onChange={(value) => setSelectedSeedId(value)}
          />
        </Space>
      </Card>

      <Card title="新增来源记录">
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            seed_target_id: selectedSeedId,
            status: "captured",
          }}
          onFinish={(values) => createMutation.mutate(values)}
        >
          <Form.Item label="所属种子" name="seed_target_id" rules={[{ required: true }]}>
            <Select options={seedOptions} />
          </Form.Item>
          <Form.Item label="来源 URL" name="source_url" rules={[{ required: true }]}>
            <Input placeholder="https://example.com/profile" />
          </Form.Item>
          <Form.Item label="发布时间" name="published_at">
            <Input placeholder="2026-03-21T08:00:00" />
          </Form.Item>
          <Form.Item label="存储路径" name="storage_path">
            <Input placeholder="data/snapshots/demo.html" />
          </Form.Item>
          <Form.Item label="状态" name="status" rules={[{ required: true }]}>
            <Select
              options={[
                { value: "captured", label: "captured" },
                { value: "verified", label: "verified" },
                { value: "failed", label: "failed" },
              ]}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={createMutation.isPending}>
            新增来源
          </Button>
        </Form>
      </Card>

      <Card title="来源列表">
        <Table<SourceSnapshot>
          rowKey="id"
          loading={sourcesQuery.isLoading}
          dataSource={sourcesQuery.data ?? []}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "种子", dataIndex: "seed_target_id", width: 96 },
            { title: "来源 URL", dataIndex: "source_url" },
            { title: "发布时间", dataIndex: "published_at", width: 200 },
            { title: "存储路径", dataIndex: "storage_path", width: 240 },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => <Tag color={value === "verified" ? "green" : "blue"}>{value}</Tag>,
            },
            {
              title: "操作",
              key: "actions",
              render: (_, record) => (
                <Button
                  size="small"
                  loading={updateMutation.isPending}
                  onClick={() =>
                    updateMutation.mutate({
                      id: record.id,
                      payload: {
                        status: record.status === "verified" ? "captured" : "verified",
                        storage_path: record.storage_path
                          ? `${record.storage_path}.updated`
                          : "data/snapshots/updated.html",
                      },
                    })
                  }
                >
                  快速修改
                </Button>
              ),
            },
            {
              title: "抓取",
              key: "capture",
              render: (_, record) => (
                <Button
                  size="small"
                  loading={enqueueCaptureMutation.isPending}
                  onClick={() => enqueueCaptureMutation.mutate(record.id)}
                >
                  加入抓取队列
                </Button>
              ),
            },
            {
              title: "抽取",
              key: "extractTerms",
              render: (_, record) => (
                <Space>
                  <Button
                    size="small"
                    loading={enqueueExtractTermsMutation.isPending}
                    disabled={!record.storage_path}
                    onClick={() => enqueueExtractTermsMutation.mutate(record.id)}
                  >
                    加入标准项抽取队列
                  </Button>
                  <Button
                    size="small"
                    loading={enqueueAnnouncementListMutation.isPending}
                    disabled={!record.storage_path}
                    onClick={() => enqueueAnnouncementListMutation.mutate(record.id)}
                  >
                    加入任免列表解析队列
                  </Button>
                  <Button
                    size="small"
                    loading={enqueueExtractFactsMutation.isPending}
                    disabled={record.status !== "terms_extracted"}
                    onClick={() => enqueueExtractFactsMutation.mutate(record.id)}
                  >
                    加入事实抽取队列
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
