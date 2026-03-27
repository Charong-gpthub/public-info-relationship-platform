# 后端直托管前端展示交付记录 v0

日期：`2026-03-23`

## 本轮目标

在当前本地受限环境下，前端 `vite dev / vite preview` 因 `esbuild` 子进程 `spawn EPERM` 无法直接启动，因此补一个更稳的展示方案：

- 由后端直接托管已构建的前端 `dist`
- 统一通过一个地址启动展示
- 保持 `/api/*` 接口不受影响

## 已完成内容

- `backend/app/main.py`
  - 新增对 `frontend/dist` 的静态托管
  - 挂载 `/assets`
  - 新增 `/`、`/workspace`、`/workspace/*`、`/admin`、`/admin/*` 的 SPA 回退
- `backend/tests/test_app_skeleton.py`
  - 新增根路径和前端路由可访问测试

## 验证结果

- `python -m unittest backend.tests.test_app_skeleton`
- `python -m unittest discover -s backend/tests -p "test_*.py"`
- `node frontend/tests/workspace-pages-smoke.test.mjs`
- `pnpm typecheck`
- `pnpm build`

结果：全部通过。

## 当前展示启动方式

- 启动命令：
  - `python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000`
- 展示地址：
  - `http://127.0.0.1:8000/`

## 备注

- 当前环境下，不再依赖单独前端开发服务器即可展示 MVP。
- 这属于展示与本地试用增强，不改变既有 API 边界和数据模型。
