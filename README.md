# SDS平台后端基础框架

## 项目简介

SDS平台多端口后端框架，采用领域驱动设计（DDD）架构，支持四个独立端口（用户端、工厂端、管理端、开发端），实现子账号端口隔离功能。

## 技术栈

- **Web框架**: FastAPI + Uvicorn
- **数据库**: MongoDB + Motor（异步驱动）
- **数据验证**: Pydantic + pydantic-settings
- **认证授权**: PyJWT + python-jose + bcrypt
- **日志系统**: Loguru
- **测试框架**: pytest

## 环境要求

- Python 3.11+
- MongoDB 5.0+
- Miniconda 或 Anaconda

## 安装步骤（Miniconda）

### 1. 创建conda环境

```bash
# 进入项目目录
cd /home/cc/CODE/Project/RD

# 创建conda环境（指定Python 3.11）
conda create -n sds-backend python=3.11 -y

# 激活环境
conda activate sds-backend
```

### 2. 安装依赖

#### 方式一：使用requirements.txt（推荐）

```bash
# 基础依赖
pip install -r requirements.txt

# 或安装包含开发依赖的版本
pip install -r requirements.txt -r requirements-dev.txt
```

#### 方式二：使用pyproject.toml

```bash
# 安装项目及其依赖
pip install -e .

# 安装开发依赖
pip install -e ".[dev]"
```

### 3. 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑配置文件
nano .env
```

主要配置项：

```env
# MongoDB配置
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_USERNAME=admin
MONGODB_PASSWORD=password123
MONGODB_DATABASE=sds_platform

# JWT配置
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440

# 微信登录配置（可选）
WECHAT_APP_ID=your-wechat-app-id
WECHAT_APP_SECRET=your-wechat-app-secret
```

### 4. 准备MongoDB

确保MongoDB已安装并运行：

```bash
# 启动MongoDB服务（根据您的系统）
# Linux
sudo systemctl start mongod

# macOS (Homebrew)
brew services start mongodb-community

# Windows
net start MongoDB
```

## 运行应用

### 开发模式

```bash
# 激活环境
conda activate sds-backend

# 进入项目目录
cd /home/cc/CODE/Project/RD

# 启动开发服务器（自动重载）
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 生产模式

```bash
# 激活环境
conda activate sds-backend

# 进入项目目录
cd /home/cc/CODE/Project/RD

# 启动生产服务器
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker部署

```bash
# 构建镜像
docker build -t sds-backend .

# 运行容器
docker run -d -p 8000:8000 --name sds-backend sds-backend
```

## 访问应用

- **API文档**: http://localhost:8000/docs
- **ReDoc文档**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/health

## 项目结构

```
SDS平台后端/
├── pyproject.toml          # 项目配置和依赖
├── requirements.txt        # 依赖列表
├── config.yaml             # 应用配置
├── .env.example            # 环境变量示例
├── README.md               # 项目说明
├── src/
│   ├── main.py             # 应用入口
│   ├── core/               # 核心配置
│   │   ├── config.py       # 配置类
│   │   ├── constants.py    # 常量定义
│   │   ├── port_config.py  # 端口配置
│   │   ├── security.py     # 安全模块
│   │   └── logging.py      # 日志配置
│   ├── domain/             # 领域层（DDD）
│   │   ├── entities/       # 实体类
│   │   ├── value_objects/  # 值对象
│   │   ├── services/       # 领域服务
│   │   └── repositories/   # 仓储接口
│   ├── application/        # 应用层
│   │   ├── use_cases/      # 用例实现
│   │   └── dto/            # 数据传输对象
│   ├── infrastructure/     # 基础设施层
│   │   ├── database/       # 数据库实现
│   │   └── auth/           # 认证基础设施
│   └── interfaces/         # 接口层
│       ├── api/            # API路由
│       └── middleware/     # 中间件
├── tests/                  # 测试文件
└── logs/                   # 日志目录
```

## 核心功能

### 1. 多端口认证体系

- 统一账号体系，支持同一套账号登录所有端口
- 各端口拥有独立的Token认证
- 子账号端口隔离：各端创建的子账号仅能在对应端口登录

### 2. 端口类型

| 端口 | 功能 | 说明 |
|------|------|------|
| 用户端 | 店铺管理、订单提交、记账功能 | 普通用户使用 |
| 工厂端 | 订单接收、生产管理 | 工厂管理人员使用 |
| 管理端 | 模板管理、产品管理 | 平台管理员使用 |
| 开发端 | 账号分析、异常处理 | 开发人员使用 |

### 3. API接口

#### 认证模块

- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/token/refresh` - 刷新Token
- `POST /api/v1/auth/logout` - 退出登录
- `GET /api/v1/auth/me` - 获取当前用户信息

#### 各端口子账号管理

- `POST /api/v1/user/subaccounts` - 创建用户端子账号
- `POST /api/v1/factory/subaccounts` - 创建工厂端子账号
- `POST /api/v1/admin/subaccounts` - 创建管理端子账号
- `POST /api/v1/dev/subaccounts` - 创建开发端子账号

## 开发指南

### 代码规范

```bash
# 代码格式化
black src/

# 导入排序
isort src/

# 代码检查
ruff check src/

# 类型检查
mypy src/
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行并生成覆盖率报告
pytest --cov=src --cov-report=html

# 查看覆盖率报告
open htmlcov/index.html
```

### 创建新功能

1. 在 `src/domain/entities/` 中创建实体
2. 在 `src/domain/repositories/` 中定义仓储接口
3. 在 `src/infrastructure/database/repositories/` 中实现仓储
4. 在 `src/application/use_cases/` 中创建用例
5. 在 `src/interfaces/api/v1/` 中创建API路由

## 常见问题

### 1. MongoDB连接失败

确保MongoDB服务已启动，并且配置正确：

```bash
# 检查MongoDB状态
sudo systemctl status mongod

# 或在本地测试连接
mongosh --host localhost --port 27017
```

### 2. 依赖安装失败

尝试升级pip后重新安装：

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. 端口被占用

修改启动端口：

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8001
```

## License

MIT License

