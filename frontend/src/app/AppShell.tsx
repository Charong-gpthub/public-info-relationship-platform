import { ConfigProvider, Layout, Menu, Typography } from "antd";
import { BrowserRouter, Link, Outlet, Route, Routes } from "react-router-dom";

import { routes } from "./routes";

const { Header, Content, Sider } = Layout;

function ShellLayout() {
  const items = [
    { key: "/workspace/manual", label: <Link to="/workspace/manual">使用说明页</Link> },
    { key: "/workspace/projects", label: <Link to="/workspace/projects">研究工作台</Link> },
    { key: "/workspace/seeds", label: <Link to="/workspace/seeds">种子页</Link> },
    { key: "/workspace/sources", label: <Link to="/workspace/sources">来源页</Link> },
    { key: "/workspace/terms", label: <Link to="/workspace/terms">标准项页</Link> },
    { key: "/workspace/facts", label: <Link to="/workspace/facts">事实页</Link> },
    { key: "/workspace/relations", label: <Link to="/workspace/relations">关系页</Link> },
    { key: "/workspace/timeline-results", label: <Link to="/workspace/timeline-results">时间线结果页</Link> },
    { key: "/admin/tasks", label: <Link to="/admin/tasks">后台任务页</Link> },
    { key: "/admin/change-sets", label: <Link to="/admin/change-sets">变更集页</Link> },
    { key: "/admin/fact-reviews", label: <Link to="/admin/fact-reviews">事实审核页</Link> },
    { key: "/admin/term-reviews", label: <Link to="/admin/term-reviews">标准项审核页</Link> },
    { key: "/admin/relation-reviews", label: <Link to="/admin/relation-reviews">关系审核页</Link> },
    { key: "/admin/review-logs", label: <Link to="/admin/review-logs">审计日志页</Link> },
  ];

  return (
    <ConfigProvider
      theme={{
        token: {
          colorPrimary: "#1f4b99",
          borderRadius: 10,
        },
      }}
    >
      <BrowserRouter>
        <Layout style={{ minHeight: "100vh" }}>
          <Sider width={240} theme="light">
            <div style={{ padding: 20 }}>
              <Typography.Title level={4} style={{ margin: 0 }}>
                公开信息关系研究平台
              </Typography.Title>
              <Typography.Text type="secondary">最小实现骨架</Typography.Text>
            </div>
            <Menu mode="inline" items={items} defaultSelectedKeys={["/workspace/projects"]} />
          </Sider>
          <Layout>
            <Header
              style={{
                background: "linear-gradient(90deg, #f5f8ff 0%, #eef4ff 100%)",
                borderBottom: "1px solid #d9e3f0",
                paddingInline: 24,
                display: "flex",
                alignItems: "center",
              }}
            >
              <Typography.Text>
                先打通项目、种子、来源、结果与留痕的最小主链路
              </Typography.Text>
            </Header>
            <Content style={{ padding: 24 }}>
              <Routes>
                <Route element={<Outlet />}>
                  {routes.map((route) => (
                    <Route key={route.path} path={route.path} element={route.element} />
                  ))}
                </Route>
              </Routes>
            </Content>
          </Layout>
        </Layout>
      </BrowserRouter>
    </ConfigProvider>
  );
}

export function AppShell() {
  return <ShellLayout />;
}
