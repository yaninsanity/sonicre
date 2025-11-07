# Sonicre MVP - Music Co-Creation Learning Platform

## 🎵 项目概述

Sonicre 是一个音乐共创学习平台，结合 AI 音乐生成和静态教育资源，帮助用户在创作过程中学习音乐知识。

### 核心特性

- ✅ **用户认证与配额管理** - JWT 认证，灵活的配额系统
- ✅ **音乐生成** - 异步音乐生成服务，支持重试机制
- ✅ **智能学习资料推荐** - 根据音乐类型自动推荐教育内容
- ✅ **管理后台** - Jazzmin 美化的 Django Admin
- ✅ **RESTful API** - 完整的 DRF API 端点

## 📐 技术架构

### 后端技术栈

- **Framework**: Django 5.0 + Django REST Framework
- **认证**: JWT (SimpleJWT)
- **数据库**: PostgreSQL 16 (生产) / SQLite (开发)
- **任务队列**: Celery (Phase 1: 内联执行)
- **异步 HTTP**: aiohttp
- **加密**: django-fernet-fields
- **Admin UI**: Jazzmin

## 🗂️ 项目结构

```
sonicre/
├── backend/
│   ├── sonicre/               # Django 项目配置
│   ├── system_config/         # 系统配置模块
│   ├── users/                 # 用户模块
│   ├── learning_material/     # 学习资料模块
│   ├── musicgen/              # 音乐生成模块
│   ├── manage.py
│   └── requirements.txt
├── data/                      # 音频文件存储
├── docker-compose.yml
└── README.md
```

## 🚀 快速开始

### 本地开发

```bash
# 1. 安装依赖
cd backend
pip install -r requirements.txt

# 2. 配置环境
cp .env.example .env

# 3. 运行迁移
python manage.py migrate

# 4. 创建超级用户
python manage.py createsuperuser

# 5. 初始化系统配置
python manage.py shell
>>> from system_config.models import SystemConfig
>>> config = SystemConfig.objects.create(
...     default_unlimited=False,
...     default_quota_max=100,
...     musicapi_api_key='your-key'
... )
>>> exit()

# 6. 启动服务器
python manage.py runserver
```

## 📚 API 端点

### 认证
- `POST /api/auth/register/` - 用户注册
- `POST /api/auth/login/` - 用户登录
- `POST /api/auth/logout/` - 用户登出
- `GET /api/auth/quota/` - 查看配额

### 学习资料
- `GET /api/learning/categories/` - 分类列表
- `GET /api/learning/materials/` - 资料列表
- `GET /api/learning/genre/{genre}/` - 按类型获取资料
- `POST /api/learning/progress/` - 标记完成

### 音乐生成
- `POST /api/music/create/` - 创建会话
- `GET /api/music/status/{id}/` - 查看状态
- `GET /api/music/history/` - 历史记录

## 🔧 技术说明

### 核心设计决策

1. **取消 Whisper 模块** - 使用数据库管理的静态学习资料代替 AI 反馈
2. **简化反馈机制** - 根据音乐类型自动匹配预设教程
3. **内联任务执行** - Phase 1 使用 `CELERY_TASK_ALWAYS_EAGER=True`，无需 Redis

### 数据模型

- **SystemConfig**: 单例配置模型
- **UserProfile**: 扩展用户，管理配额和 JWT
- **LearningCategory/Material**: 学习资料分类和内容
- **MusicGenSession**: 音乐生成会话，关联学习资料

## 📄 许可

MIT License
