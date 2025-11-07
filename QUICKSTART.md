# Sonicre MVP - 快速启动指南

## 📋 前置检查

- ✅ Python 3.12+ 已安装
- ✅ Git 已安装
- ✅ 终端/命令行工具

## 🚀 一键启动 (推荐)

### Linux / macOS

```bash
# 1. 克隆仓库
git clone <repository-url>
cd sonicre

# 2. 运行自动化脚本
chmod +x setup.sh
./setup.sh

# 3. 启动服务器
cd backend
source venv/bin/activate
python manage.py runserver
```

### Windows

```cmd
# 1. 克隆仓库
git clone <repository-url>
cd sonicre

# 2. 手动执行以下步骤:
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 3. 复制环境配置
copy .env.example .env

# 4. 运行迁移
python manage.py migrate
python manage.py init_config
python manage.py seed_materials

# 5. 创建管理员
python manage.py createsuperuser

# 6. 启动服务器
python manage.py runserver
```

## 🌐 访问应用

启动成功后访问:

- **API 根路径**: http://localhost:8000/api/
- **Admin 后台**: http://localhost:8000/admin/
- **API 文档**: 见 README.md

## ✅ 初始化检查清单

1. ☑️ 数据库迁移完成
2. ☑️ SystemConfig 已创建
3. ☑️ 学习资料已导入 (Rock, Jazz, Electronic, Classical, General)
4. ☑️ 超级用户已创建
5. ☑️ 开发服务器运行正常

## 🔧 必要的后续配置

### 1. 设置 MusicAPI 密钥

1. 访问 http://localhost:8000/admin/
2. 登录管理后台
3. 进入 **System Configuration**
4. 编辑唯一的配置记录
5. 设置 `musicapi_api_key` 字段
6. 保存

### 2. 添加更多学习资料 (可选)

1. 进入 **Learning Materials → Learning Materials**
2. 点击 "Add Learning Material"
3. 选择分类、填写标题和内容
4. 设置难度级别和显示顺序

### 3. 创建测试用户

使用 API 或 Admin 后台创建测试用户进行功能测试。

## 🧪 API 测试

### 1. 用户注册

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123",
    "password_confirm": "TestPass123"
  }'
```

响应会包含 JWT 令牌:

```json
{
  "access": "eyJ0eXAiOiJKV1QiLC...",
  "refresh": "eyJ0eXAiOiJKV1QiLC...",
  "user": {
    "id": "uuid",
    "username": "testuser",
    "is_unlimited": false,
    "max_quota": 100,
    "used_quota": 0,
    "quota_remaining": 100
  }
}
```

### 2. 查看学习资料分类

```bash
curl -X GET http://localhost:8000/api/learning/categories/ \
  -H "Authorization: Bearer <access_token>"
```

### 3. 查看 Rock 类型的学习资料

```bash
curl -X GET http://localhost:8000/api/learning/genre/Rock/ \
  -H "Authorization: Bearer <access_token>"
```

## 🐛 常见问题

### 问题 1: 导入错误 "No module named 'xxx'"

**解决方案**: 确保虚拟环境已激活，并重新安装依赖

```bash
pip install -r requirements.txt
```

### 问题 2: 数据库错误

**解决方案**: 删除数据库文件并重新迁移

```bash
rm db.sqlite3
python manage.py migrate
python manage.py init_config
python manage.py seed_materials
python manage.py createsuperuser
```

### 问题 3: SystemConfig 不存在错误

**解决方案**: 运行初始化命令

```bash
python manage.py init_config
```

### 问题 4: 端口 8000 已被占用

**解决方案**: 使用其他端口

```bash
python manage.py runserver 8080
```

## 📚 下一步

- 阅读完整的 [README.md](../README.md)
- 查看 API 文档了解所有端点
- 探索 Admin 后台管理界面
- 开始开发前端应用

## 💡 开发技巧

### 查看所有可用命令

```bash
python manage.py help
```

### 启用 DEBUG 日志

编辑 `.env`:

```env
DEBUG=True
```

### 创建数据库备份

```bash
python manage.py dumpdata > backup.json
```

### 恢复数据库

```bash
python manage.py loaddata backup.json
```

## 🎓 学习资源

- Django 官方文档: https://docs.djangoproject.com/
- DRF 文档: https://www.django-rest-framework.org/
- JWT 认证: https://django-rest-framework-simplejwt.readthedocs.io/

---

**祝您开发愉快！** 🎉
