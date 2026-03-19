# 📦 供应链管理系统

轻量级 Docker 部署的供应链人员信息管理系统。

## 功能特性

- ✅ 用户权限管理（管理员/普通用户）
- ✅ 联系人增删改查
- ✅ 变更记录追踪
- ✅ 响应式设计，支持移动端
- ✅ Docker 一键部署
- ✅ 多人协作维护

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | Python 3.11 + FastAPI |
| 前端 | Vue 3 + Element Plus |
| 数据库 | SQLite |
| 认证 | JWT Token |
| 部署 | Docker + Docker Compose |

## 快速开始

### 1. 克隆项目

```bash
git clone <repo-url>
cd supply-chain-system
```

### 2. Docker 启动（生产环境）

```bash
docker-compose up -d
```

### 3. 访问系统

- 前端界面：http://localhost:5173
- API 接口：http://localhost:8000
- API 文档：http://localhost:8000/docs

### 4. 默认管理员账号

- 用户名：`admin`
- 密码：`admin123`
- 首次登录后请修改密码

## API 接口

### 认证相关

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 用户登录 |
| POST | `/api/auth/register` | 用户注册 |

### 联系人管理

| 方法 | 路径 | 权限 | 说明 |
|------|------|------|------|
| GET | `/api/contacts` | 所有用户 | 获取联系人列表 |
| POST | `/api/contacts` | 管理员 | 新增联系人 |
| GET | `/api/contacts/{id}` | 所有用户 | 获取联系人详情 |
| PUT | `/api/contacts/{id}` | 管理员 | 更新联系人 |
| DELETE | `/api/contacts/{id}` | 管理员 | 删除联系人 |
| GET | `/api/contacts/{id}/logs` | 所有用户 | 查看变更记录 |

### 用户管理

| 方法 | 路径 | 权限 | 说明 |
|------|------|------|------|
| GET | `/api/users` | 管理员 | 获取用户列表 |

## 环境变量

后端服务可配置的环境变量：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `SECRET_KEY` | JWT 加密密钥 | `your-secret-key-change-this-in-production` |
| `DEBUG` | 调试模式 | `false` |

## 项目结构

```
supply-chain-system/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 应用入口
│   │   ├── config.py        # 配置文件
│   │   ├── models.py        # SQLAlchemy 数据模型
│   │   ├── schemas.py       # Pydantic 数据验证
│   │   ├── auth.py          # JWT 认证模块
│   │   └── crud.py          # 数据库操作
│   ├── requirements.txt     # Python 依赖
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.vue          # Vue 应用主文件
│   │   ├── components/      # Vue 组件
│   │   ├── router/          # 路由配置
│   │   └── main.js          # 应用入口
│   ├── package.json
│   └── Dockerfile
└── docker-compose.yml       # Docker 编排配置
```

## 开发模式

### 后端开发

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

## 部署说明

### 生产环境部署

1. 修改 `docker-compose.yml` 中的 `SECRET_KEY` 为强随机字符串
2. 设置正确的 CORS 白名单
3. 使用反向代理（如 Nginx）提供 HTTPS 访问
4. 定期备份数据卷 `/app/data/supply_chain.db`

### Nginx 反向代理示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://frontend:5173;
        proxy_set_header Host $host;
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 注意事项

⚠️ **安全提示**

- 首次部署后请立即修改默认密码
- 生产环境务必使用 SSL/TLS 加密
- 定期更新依赖包安全补丁
- 数据库文件请做好备份

✅ **数据持久化**

- SQLite 数据库文件位于 `backend/data/supply_chain.db`
- Docker 容器重启后数据不会丢失
- 建议定期备份整个 `data` 目录

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系开发团队。
