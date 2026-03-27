import { useQuery } from "@tanstack/react-query";
import { Alert, Card, Space, Table, Typography } from "antd";

import { listAdminReviewLogs } from "../lib/api";
import type { AdminReviewLog } from "../types/workspace";

export function ReviewLogsPage() {
  const reviewLogsQuery = useQuery({
    queryKey: ["admin-review-logs"],
    queryFn: listAdminReviewLogs,
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>审计日志页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先展示最小留痕记录，帮助核对哪些对象被修改以及对应的变更集。
        </Typography.Paragraph>
      </div>

      {reviewLogsQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="审计日志加载失败"
          description={
            reviewLogsQuery.error instanceof Error ? reviewLogsQuery.error.message : "unknown error"
          }
        />
      ) : null}

      <Card title="审计日志列表">
        <Table<AdminReviewLog>
          rowKey="id"
          loading={reviewLogsQuery.isLoading}
          dataSource={reviewLogsQuery.data ?? []}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "变更集", dataIndex: "change_set_id", width: 100, render: (value: number | null) => value ?? "-" },
            { title: "实体类型", dataIndex: "entity_type", width: 160 },
            { title: "实体 ID", dataIndex: "entity_id", width: 100 },
            { title: "动作", dataIndex: "action", width: 120 },
            { title: "原因", dataIndex: "reason" },
          ]}
        />
      </Card>
    </Space>
  );
}
