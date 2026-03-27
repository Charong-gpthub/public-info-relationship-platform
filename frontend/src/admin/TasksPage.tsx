import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Alert, Button, Card, Space, Table, Tag, Typography } from "antd";

import { listAdminTasks, runPendingAdminTasks } from "../lib/api";
import type { AdminTaskRun } from "../types/workspace";

export function TasksPage() {
  const queryClient = useQueryClient();
  const tasksQuery = useQuery({
    queryKey: ["admin-tasks"],
    queryFn: listAdminTasks,
  });
  const runPendingMutation = useMutation({
    mutationFn: () => runPendingAdminTasks(10),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["admin-tasks"] });
    },
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>后台任务页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先展示最小可用的重算任务记录，帮助核对修改后的待重算对象。
        </Typography.Paragraph>
      </div>

      {tasksQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="后台任务加载失败"
          description={tasksQuery.error instanceof Error ? tasksQuery.error.message : "unknown error"}
        />
      ) : null}

      {runPendingMutation.data ? (
        <Alert
          type="success"
          showIcon
          message="待处理任务执行完成"
          description={`processed=${runPendingMutation.data.processed}, completed=${runPendingMutation.data.completed}, failed=${runPendingMutation.data.failed}`}
        />
      ) : null}

      <Card
        title="任务列表"
        extra={
          <Button
            type="primary"
            loading={runPendingMutation.isPending}
            onClick={() => runPendingMutation.mutate()}
          >
            执行待处理任务
          </Button>
        }
      >
        <Table<AdminTaskRun>
          rowKey="id"
          loading={tasksQuery.isLoading}
          dataSource={tasksQuery.data ?? []}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "任务类型", dataIndex: "task_type", width: 180 },
            {
              title: "状态",
              dataIndex: "status",
              width: 120,
              render: (value: string) => (
                <Tag color={value === "pending" ? "orange" : "green"}>{value}</Tag>
              ),
            },
            { title: "载荷", dataIndex: "payload_json" },
            { title: "错误信息", dataIndex: "error_message", render: (value: string | null) => value ?? "-" },
          ]}
        />
      </Card>
    </Space>
  );
}
