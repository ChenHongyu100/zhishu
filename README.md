# 知枢AI 智能体平台

<div align="center">

**全栈 AI 驱动的文档处理与 RAG 聊天系统**

[![Django](https://img.shields.io/badge/Django-4.2-green)](https://www.djangoproject.com/)
[![Vue](https://img.shields.io/badge/Vue-3.4-blue)](https://vuejs.org/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

## 项目简介

**知枢** 是一个功能完整的 AI 智能体平台，集成了多模态文档处理、RAG（检索增强生成）聊天、知识库管理、会议分析等核心功能。支持 7+ 主流 AI 提供商，开箱即用。

### 核心特性

- **多 AI 提供商支持** - 智谱 AI、OpenAI、DeepSeek、讯飞星火、Moonshot、OpenRouter、SiliconFlow
- **智能文档处理** - 支持 Word、PDF 等多种格式的文档上传与解析
- **RAG 聊天系统** - 基于 ChromaDB 的向量检索 + BM25 关键词检索
- **知识库管理** - 灵活的知识库组织与文档管理
- **会议记录分析** - AI 自动分析会议内容并生成结构化记录
- **流式响应** - Server-Sent Events 实时流式输出
- **Docker 部署** - 一键部署，生产环境就绪

---

## 快速开始

### 方式一：Docker 部署（推荐）

```bash
# 克隆项目
git clone <repository-url>
cd zjjz

# 配置环境变量
cp zj-item/zj-b/.env.example zj-item/zj-b/.env
# 编辑 .env 文件，配置数据库和 API 密钥

# 启动服务
docker-compose up -d

# 访问
# 前端: http://localhost
# 后端: http://localhost:8000
```

### 方式二：本地开发

#### 后端 (Django)

```bash
cd zj-item/zj-b

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 数据库迁移
python manage.py migrate

# 创建管理员
python create_user.py

# 启动开发服务器
python manage.py runserver  # Port 8000
```

#### 前端 (Vue.js)

```bash
cd zj-item/zj-f

# 安装依赖
npm install

# 启动开发服务器
npm run dev  # Port 3000

# 生产构建
npm run build
```

---

## 项目结构

```
zjjz/
├── docker-compose.yml          # Docker 编排配置
├── README.md                   # 项目说明文档
├── CLAUDE.md                   # AI 助手指导文档
│
└── zj-item/
    ├── zj-b/                   # 后端 (Django REST Framework)
    │   ├── config/             # Django 配置
    │   │   ├── settings.py     # 主配置文件
    │   │   └── urls.py         # URL 路由
    │   ├── users/              # 用户认证模块
    │   │   ├── models.py       # 自定义用户模型
    │   │   └── admin.py        # 管理界面配置
    │   ├── document_processor/ # 核心业务逻辑
    │   │   ├── models.py       # 数据模型
    │   │   ├── views.py        # API 视图
    │   │   ├── serializers.py  # 数据序列化器
    │   │   ├── services.py     # 文档处理服务
    │   │   ├── llm_service.py  # LLM 统一接口
    │   │   ├── vector_service.py # 向量数据库服务
    │   │   └── meeting_service.py # 会议分析服务
    │   ├── media/              # 上传文件存储
    │   ├── logs/               # 日志文件
    │   └── chroma_db/          # ChromaDB 数据
    │
    └── zj-f/                   # 前端 (Vue 3 + Vite)
        ├── src/
        │   ├── components/     # Vue 组件
        │   │   ├── Login.vue           # 登录页面
        │   │   ├── ChatInterface.vue   # 聊天界面
        │   │   ├── KnowledgeBase.vue   # 知识库管理
        │   │   ├── ConfigPage.vue      # 配置页面
        │   │   └── Sidebar.vue         # 侧边栏导航
        │   ├── api/             # API 封装
        │   ├── router.js        # 路由配置
        │   └── main.js          # 应用入口
        ├── index.html           # HTML 模板
        └── vite.config.js       # Vite 配置
```

---

## 技术栈

### 后端
- **框架**: Django 4.2 + Django REST Framework
- **认证**: JWT (rest_framework_simplejwt)
- **向量数据库**: ChromaDB
- **文档处理**: python-docx
- **LLM 集成**: OpenAI Python SDK

### 前端
- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite 5
- **HTTP 客户端**: Axios
- **样式**: CSS3 (原生)

### DevOps
- **容器化**: Docker + Docker Compose
- **Web 服务器**: Nginx (生产环境)
- **应用服务器**: Gunicorn (生产环境)

---

## 核心功能

### 1. AI 聊天对话
- 支持流式响应 (SSE)
- 多模型切换
- 对话历史记录
- 深度思考模式

### 2. 知识库管理
- 创建/编辑/删除知识库
- 上传文档（Word、PDF、TXT）
- 文档向量化
- 知识库检索

### 3. RAG 检索增强
- 向量相似度搜索
- BM25 关键词搜索
- 混合检索策略

### 4. 会议记录分析
- 会议内容上传
- AI 自动分析
- 结构化输出
- 导出 Word 文档

### 5. 模型配置
- 动态配置 AI 提供商
- API 密钥管理
- 模型参数设置
- 激活/切换模型

---

## API 端点

### 认证
- `POST /api/auth/login/` - 用户登录
- `POST /api/auth/logout/` - 用户登出
- `GET /api/auth/user/` - 获取当前用户
- `POST /api/auth/token/refresh/` - 刷新令牌

### 聊天
- `POST /api/chat/` - 普通聊天
- `POST /api/chat/stream/` - 流式聊天

### 知识库
- `GET/POST /api/knowledge-bases/` - 知识库列表/创建
- `PUT/DELETE /api/knowledge-bases/{id}/` - 更新/删除知识库
- `POST /api/knowledge-bases/{id}/upload_document/` - 上传文档
- `POST /api/knowledge-bases/{id}/search/` - 搜索

### 更多 API 文档请查看 [CLAUDE.md](../CLAUDE.md)

---

## 配置说明

### 环境变量

参考 `zj-item/zj-b/.env.example` 文件：

```bash
# Django 配置
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# 数据库
DB_ENGINE=mysql
DB_HOST=127.0.0.1
DB_NAME=zjjz
DB_USER=zjjz
DB_PASSWORD=your-password

# AI 提供商（配置一个或多个）
SF_DEEPSEEK_API_KEY=your-zhipu-api-key
OPENAI_API_KEY=your-openai-api-key
DEEPSEEK_API_KEY=your-deepseek-api-key
```

### 数据库

支持 **MySQL**（生产环境）和 **SQLite**（开发环境）：

```bash
# 使用 SQLite（默认）
DB_ENGINE=sqlite

# 使用 MySQL
DB_ENGINE=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=zjjz
DB_USER=zjjz
DB_PASSWORD=your-password
```

---

## 用户管理

### 创建用户

```bash
cd zj-item/zj-b

# 交互式创建
python create_user.py

# 批量创建
python create_user.py --batch users.json
```

### 管理员登录

访问 `/admin` 进入 Django 管理后台。

---

## 部署指南

### Docker 部署

```bash
# 构建镜像
docker build -t zjjz-backend:v0.2 -f zj-item/zj-b/Dockerfile ./zj-item/zj-b
docker build -t zjjz-frontend:v0.2 -f zj-item/zj-f/Dockerfile ./zj-item/zj-f

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 生产环境注意事项

1. **修改 `DEBUG=False`**
2. **配置强密码和密钥**
3. **使用 HTTPS**
4. **配置防火墙**
5. **定期备份数据库**

---

## 常见问题

### 登录一直加载？
- 检查数据库连接配置
- 确认数据库服务正常运行
- 查看 `logs/django.log` 日志

### Docker 环境网络问题？
- 使用 `network_mode: host` 解决容器网络隔离
- 详见 [CLAUDE.md](../CLAUDE.md) 中的故障排除部分

### ChromaDB 错误？
- 确保 `chroma_db/` 目录有写权限
- 检查磁盘空间

---

## 开发指南

### 代码规范
- **后端**: 遵循 PEP 8
- **前端**: 遵循 Vue 3 风格指南
- **提交**: 使用清晰的提交信息

### 测试
```bash
# 后端测试
cd zj-item/zj-b
python manage.py test

# 前端测试（需先配置测试框架）
cd zj-item/zj-f
npm run test
```

---

## 许可证

MIT License

---

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
