# MD Notes - Markdown 笔记管理平台

一个支持多用户协作的 Markdown 笔记管理平台，基于 Vue 3 + FastAPI + SQLite 构建。

---

## 目录
    
- [功能特性](#功能特性)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [本地开发](#本地开发)
- [打包构建](#打包构建)
- [服务器部署](#服务器部署)
- [环境变量说明](#环境变量说明)
- [API 文档](#api-文档)
- [常见问题](#常见问题)

---

## 功能特性

- 用户注册/登录（JWT 认证）
- Markdown 富文本编辑器（分屏预览、工具栏、语法高亮、快捷键）
- 笔记 CRUD、自动保存（2秒防抖）
- 标签管理、按标签筛选
- 全文搜索（SQLite FTS5）
- 收藏、置顶
- 图片粘贴上传
- 笔记分享（指定用户 / 公开链接）
- 笔记导出为 .md 文件
- 个人资料管理、修改密码
- Redis 缓存（可选，支持内存回退）
- Docker 一键部署

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Pinia + md-editor-v3 |
| 后端 | Python + FastAPI + SQLAlchemy + SQLite |
| 缓存 | Redis（可选） |
| 部署 | Docker + Docker Compose + Nginx |

---

## 项目结构

```
├── docker-compose.yml          # Docker 编排配置
├── .env                        # 环境变量（本地开发/Docker 共用）
├── backend/                    # 后端服务
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI 入口
│       ├── config.py           # 配置管理
│       ├── database.py         # 数据库初始化
│       ├── dependencies.py     # 依赖注入（认证等）
│       ├── models/             # SQLAlchemy 数据模型
│       ├── schemas/            # Pydantic 请求/响应模型
│       ├── routers/            # API 路由
│       ├── services/           # 业务逻辑层
│       └── utils/              # 工具函数
├── frontend/                   # 前端应用
│   ├── Dockerfile
│   ├── nginx.conf              # Nginx 生产配置
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── api/                # API 请求封装
│       ├── components/         # Vue 组件
│       ├── views/              # 页面组件
│       ├── stores/             # Pinia 状态管理
│       ├── router/             # 路由配置
│       ├── types/              # TypeScript 类型
│       └── styles/             # 样式文件
```

---

## 本地开发

### 1. 环境要求

| 工具 | 最低版本 |
|------|---------|
| Python | 3.9+ |
| Node.js | 18+ |
| npm | 7+ |

### 2. 克隆项目

```bash
git clone <你的仓库地址>
cd test
```

### 3. 启动后端

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器（支持热重载）
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端启动后：
- API 地址：`http://localhost:8000`
- 自动生成的 API 文档：`http://localhost:8000/docs`（Swagger UI）
- 数据库文件自动创建在 `backend/data/notes.db`

### 4. 启动前端

```bash
# 新开一个终端，进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端启动后：
- 访问地址：`http://localhost:5173`
- Vite 已配置代理，前端 `/api/*` 请求会自动转发到后端 `http://localhost:8000`

### 5. 开始使用

1. 打开浏览器访问 `http://localhost:5173`
2. 点击「注册」创建账号
3. 登录后即可开始创建和编辑笔记

---

## 打包构建

### 前端构建

```bash
cd frontend

# TypeScript 类型检查 + Vite 构建
npm run build
```

构建产物在 `frontend/dist/` 目录，包含静态 HTML/CSS/JS 文件。

### 后端无需构建

Python 项目无需编译，直接部署源码即可。

### Docker 镜像构建

```bash
# 在项目根目录执行，构建所有服务镜像
docker-compose build

# 也可以单独构建某个服务
docker-compose build backend
docker-compose build frontend
```

构建完成后可以查看镜像：

```bash
docker images | grep notes
```

---

## 服务器部署

### 方式一：Docker Compose 部署（推荐）

这是最简单的部署方式，适合大多数场景。

#### 步骤 1：准备服务器

确保目标服务器已安装：

```bash
# 安装 Docker（以 Ubuntu 为例）
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker

# 安装 Docker Compose（如果 Docker 版本较旧）
sudo apt install docker-compose-plugin
# 或
sudo pip install docker-compose
```

#### 步骤 2：上传项目到服务器

```bash
# 方式 A：通过 Git
ssh user@your-server
git clone <你的仓库地址>
cd test

# 方式 B：通过 scp 打包上传
# 本地执行：
tar czf md-notes.tar.gz \
  --exclude='node_modules' \
  --exclude='dist' \
  --exclude='__pycache__' \
  --exclude='.venv' \
  --exclude='venv' \
  --exclude='*.db' \
  --exclude='*.db-*' \
  .

scp md-notes.tar.gz user@your-server:/opt/md-notes/

# 服务器上解压：
ssh user@your-server
cd /opt/md-notes
tar xzf md-notes.tar.gz
```

#### 步骤 3：配置环境变量

```bash
# 编辑 .env 文件，修改生产环境配置
vi .env
```

**重要：必须修改以下配置**

```env
# 生成随机密钥（必须修改！）
SECRET_KEY=在这里填入一个随机的64位字符串

# 其他配置保持默认即可
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
DATABASE_URL=sqlite:///./data/notes.db
USE_REDIS=true
REDIS_URL=redis://redis:6379/0
MAX_UPLOAD_SIZE_MB=10
UPLOAD_DIR=/app/uploads
```

生成随机密钥的方法：

```bash
# Python 方式
python3 -c "import secrets; print(secrets.token_hex(32))"

# OpenSSL 方式
openssl rand -hex 32
```

#### 步骤 4：修改端口（可选）

如果不想使用 80 端口，编辑 `docker-compose.yml`：

```yaml
frontend:
  ports:
    - "8080:80"    # 改为 8080 或其他端口
```

#### 步骤 5：启动服务

```bash
# 构建并启动所有服务（后台运行）
docker-compose up -d --build

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 仅查看后端日志
docker-compose logs -f backend
```

#### 步骤 6：验证部署

```bash
# 检查服务是否运行
curl http://localhost/api/docs

# 或在浏览器访问
# http://你的服务器IP
```

#### 常用运维命令

```bash
# 停止所有服务
docker-compose down

# 重启某个服务
docker-compose restart backend

# 更新部署（拉取新代码后）
git pull
docker-compose up -d --build

# 查看数据卷
docker volume ls | grep notes

# 备份数据库
docker cp notes-backend:/app/data/notes.db ./backup_notes.db

# 恢复数据库
docker cp ./backup_notes.db notes-backend:/app/data/notes.db
docker-compose restart backend

# 清理旧镜像
docker image prune -f
```

---

### 方式二：手动部署（不使用 Docker）

适合没有 Docker 或需要更精细控制的场景。

#### 步骤 1：安装系统依赖

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx nodejs npm

# CentOS/RHEL
sudo yum install python3 python3-pip nginx nodejs npm
```

#### 步骤 2：部署后端

```bash
# 上传项目到服务器后
cd /opt/md-notes/backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 创建数据和上传目录
mkdir -p data uploads

# 测试启动
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### 步骤 3：使用 systemd 管理后端进程

创建服务文件 `/etc/systemd/system/md-notes-backend.service`：

```ini
[Unit]
Description=MD Notes Backend
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/md-notes/backend
Environment="PATH=/opt/md-notes/backend/venv/bin"
Environment="DATABASE_URL=sqlite:///./data/notes.db"
Environment="SECRET_KEY=你的随机密钥"
Environment="USE_REDIS=false"
Environment="UPLOAD_DIR=/opt/md-notes/backend/uploads"
ExecStart=/opt/md-notes/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# 设置目录权限
sudo chown -R www-data:www-data /opt/md-notes/backend/data
sudo chown -R www-data:www-data /opt/md-notes/backend/uploads

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable md-notes-backend
sudo systemctl start md-notes-backend

# 查看状态
sudo systemctl status md-notes-backend
```

#### 步骤 4：构建前端

```bash
cd /opt/md-notes/frontend
npm install
npm run build
```

#### 步骤 5：配置 Nginx

创建配置文件 `/etc/nginx/sites-available/md-notes`：

```nginx
server {
    listen 80;
    server_name your-domain.com;    # 改为你的域名或 IP

    root /opt/md-notes/frontend/dist;
    index index.html;

    # Gzip 压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml text/javascript image/svg+xml;
    gzip_min_length 1000;

    # 前端 SPA 路由
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 反向代理后端 API
    location /api/ {
        proxy_pass http://127.0.0.1:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        client_max_body_size 10M;
    }

    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff2?)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

```bash
# 启用站点配置
sudo ln -s /etc/nginx/sites-available/md-notes /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default    # 移除默认站点

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

#### 步骤 6：配置 HTTPS（可选但推荐）

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx

# 申请证书（需要域名已解析到服务器）
sudo certbot --nginx -d your-domain.com

# 证书会自动续期，检查定时任务
sudo systemctl status certbot.timer
```

---

## 环境变量说明

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `SECRET_KEY` | `dev-secret-key...` | JWT 签名密钥，**生产环境必须修改** |
| `JWT_ALGORITHM` | `HS256` | JWT 签名算法 |
| `JWT_EXPIRATION_MINUTES` | `1440` | Token 过期时间（分钟），默认24小时 |
| `DATABASE_URL` | `sqlite:///./data/notes.db` | 数据库连接地址 |
| `USE_REDIS` | `true` | 是否启用 Redis 缓存 |
| `REDIS_URL` | `redis://redis:6379/0` | Redis 连接地址 |
| `MAX_UPLOAD_SIZE_MB` | `10` | 图片上传大小限制（MB） |
| `UPLOAD_DIR` | `/app/uploads` | 上传文件存储路径 |

---

## API 文档

后端启动后，访问以下地址查看自动生成的交互式 API 文档：

- **Swagger UI**：`http://localhost:8000/docs`
- **ReDoc**：`http://localhost:8000/redoc`

### 主要接口一览

| 模块 | 接口 | 说明 |
|------|------|------|
| 认证 | `POST /api/auth/register` | 用户注册 |
| 认证 | `POST /api/auth/login` | 用户登录 |
| 认证 | `GET /api/auth/me` | 获取当前用户信息 |
| 笔记 | `GET /api/notes` | 笔记列表（支持搜索、筛选、分页） |
| 笔记 | `POST /api/notes` | 创建笔记 |
| 笔记 | `PUT /api/notes/{id}` | 更新笔记 |
| 笔记 | `DELETE /api/notes/{id}` | 删除笔记 |
| 笔记 | `GET /api/notes/{id}/export` | 导出为 .md 文件 |
| 标签 | `GET /api/tags` | 标签列表 |
| 标签 | `POST /api/tags` | 创建标签 |
| 分享 | `POST /api/shares` | 分享给用户 |
| 分享 | `POST /api/shares/link/{id}` | 生成公开链接 |
| 上传 | `POST /api/upload/image` | 上传图片 |

---

## 常见问题

### Q: 忘记密码怎么办？

目前没有邮件重置功能。可以直接操作数据库：

```bash
# Docker 部署
docker exec -it notes-backend python3 -c "
from app.database import SessionLocal
from app.models.user import User
from app.services.auth_service import hash_password
db = SessionLocal()
user = db.query(User).filter(User.email == 'your@email.com').first()
user.hashed_password = hash_password('new_password')
db.commit()
print('Password reset done')
"
```

### Q: 如何备份数据？

```bash
# Docker 部署 - 备份数据库和上传文件
docker cp notes-backend:/app/data/notes.db ./backup/notes.db
docker cp notes-backend:/app/uploads ./backup/uploads

# 手动部署 - 直接拷贝文件
cp /opt/md-notes/backend/data/notes.db ./backup/
cp -r /opt/md-notes/backend/uploads ./backup/
```

### Q: 如何迁移到新服务器？

1. 在旧服务器上备份数据库和上传文件（见上方）
2. 在新服务器上按照[服务器部署](#服务器部署)步骤部署项目
3. 将备份文件恢复到新服务器：

```bash
# Docker 部署
docker cp ./backup/notes.db notes-backend:/app/data/notes.db
docker cp ./backup/uploads/. notes-backend:/app/uploads/
docker-compose restart backend
```

### Q: 端口被占用怎么办？

修改 `docker-compose.yml` 中的端口映射：

```yaml
frontend:
  ports:
    - "8080:80"    # 将 80 改为其他端口
```

### Q: 不想用 Redis 怎么办？

在 `.env` 中设置：

```env
USE_REDIS=false
```

系统会自动回退到内存缓存，功能完全不受影响，只是重启后缓存会丢失。

### Q: 如何查看日志排查问题？

```bash
# Docker 部署
docker-compose logs -f backend     # 后端日志
docker-compose logs -f frontend    # Nginx 日志

# 手动部署
sudo journalctl -u md-notes-backend -f    # 后端日志
sudo tail -f /var/log/nginx/error.log     # Nginx 错误日志
```
