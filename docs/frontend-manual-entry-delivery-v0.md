# 前端使用说明入口交付记录 v0

日期：`2026-03-23`

## 本轮目标

把已有的用户使用手册挂到前端可访问入口中，避免只存在于 `docs/` 文档目录里。

## 已完成内容

- 新增前端页面：
  - `frontend/src/workspace/ManualPage.tsx`
- 新增前端路由：
  - `/workspace/manual`
- 更新首页：
  - 新增“查看使用说明”快速入口
- 更新左侧导航：
  - 新增“使用说明页”

## 当前使用方式

- 左侧菜单点击“使用说明页”
- 或直接访问：
  - `http://127.0.0.1:8000/workspace/manual`

## 验证结果

- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

结果：全部通过。
