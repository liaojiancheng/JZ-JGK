# 智能采购价格管控平台 - 部署指南

## 环境要求
- Docker 20+ & Docker Compose v2+
- 或：Python 3.12 + PostgreSQL 16

## 快速启动（Docker）

```bash
# 1. 进入项目目录
cd 采购价格管控平台

# 2. 启动所有服务（PostgreSQL + FastAPI）
docker compose up -d

# 3. 等待数据库就绪后，灌入种子数据
docker compose exec app python seed.py

# 4. 打开浏览器
open http://localhost:8000/docs   # API 文档
```

## 默认账号
- 用户名: `admin`
- 密码: `admin123`

## 服务架构
```
docker compose up -d
├── db (postgres:16-alpine)    → 端口 5432
└── app (FastAPI + Uvicorn)    → 端口 8000
```

## 数据库
- PostgreSQL 16
- 数据库名: procurement_db
- 用户: procurement
- 密码: Procure2026!（生产环境请修改 .env）

## API 路由总览

| 路由 | 功能 |
|------|------|
| GET /api/materials | 物资比价列表 |
| GET /api/materials/{id}/detail | 物资详情+历史价格 |
| GET /api/match/raw-items | 待匹配原始数据 |
| POST /api/match/run | 触发智能匹配 |
| GET /api/price-index | 原料价格指数 |
| GET /api/price-index/{id} | 核价模型+成本拆解 |
| GET /api/alerts/summary | 预警汇总 |
| POST /api/import/csv | 上传CSV导入 |
| POST /api/auth/login | 登录 |
| GET /api/admin/* | 管理后台CRUD |
| GET /health | 健康检查 |

## 生产部署前检查清单
- [ ] 修改 .env 中的 APP_SECRET
- [ ] 修改 .env 中的数据库密码
- [ ] 打开 docs 页面测试所有API
- [ ] 配置 Nginx 反向代理（如需要外部访问）
