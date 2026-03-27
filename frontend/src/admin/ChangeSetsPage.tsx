import { useQuery } from "@tanstack/react-query";
import { Alert, Card, Space, Table, Tag, Typography } from "antd";

import { listAdminChangeSets } from "../lib/api";
import type { AdminChangeSet } from "../types/workspace";

export function ChangeSetsPage() {
  const changeSetsQuery = useQuery({
    queryKey: ["admin-change-sets"],
    queryFn: listAdminChangeSets,
  });

  return (
    <Space direction="vertical" size="large" style={{ display: "flex" }}>
      <div>
        <Typography.Title level={2}>变更集页</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前先记录工作台修改产生的最小变更集，后续再逐步接入批量修改和回放能力。
        </Typography.Paragraph>
      </div>

      {changeSetsQuery.error ? (
        <Alert
          type="error"
          showIcon
          message="变更集加载失败"
          description={
            changeSetsQuery.error instanceof Error ? changeSetsQuery.error.message : "unknown error"
          }
        />
      ) : null}

      <Card title="变更集列表">
        <Table<AdminChangeSet>
          rowKey="id"
          loading={changeSetsQuery.isLoading}
          dataSource={changeSetsQuery.data ?? []}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 72 },
            { title: "名称", dataIndex: "name", width: 220 },
            {
              title: "状态",
              dataIndex: "status",
              width: 120,
              render: (value: string) => (
                <Tag color={value === "applied" ? "green" : "orange"}>{value}</Tag>
              ),
            },
            { title: "摘要", dataIndex: "summary" },
          ]}
        />
      </Card>
    </Space>
  );
}
