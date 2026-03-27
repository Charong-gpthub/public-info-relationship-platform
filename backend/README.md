# Backend Skeleton

当前目录承载 `公开信息关系研究平台` 的 FastAPI、数据模型、任务入口和后端测试骨架。

- `app/`: 应用入口、配置、数据库初始化
- `api/`: 前后台接口路由
- `models/`: 首批 SQLAlchemy 模型
- `schemas/`: Pydantic 请求响应模型预留
- `services/`: 业务服务层预留
- `tasks/`: 后台任务入口
- `migrations/`: Alembic 迁移脚手架
- `tests/`: 后端最小骨架测试
- `.vendor/`: 项目内 Python 依赖目录

本阶段只搭最小骨架，不包含真实抓取器和完整规则引擎。
