# SDS平台多端口后端基础框架开发文档

## 文档信息

| 项目 | 内容 |
|------|------|
| 项目名称 | SDS平台后端基础框架 |
| 技术栈 | FastAPI + MongoDB + Motor |
| 架构模式 | 领域驱动设计（DDD） |
| 文档版本 | v1.0 |
| 创建日期 | 2026年1月 |

---

## 目录

1. [项目概述](#一项目概述)
2. [项目架构设计](#二项目架构设计)
3. [数据库设计](#三数据库设计)
4. [端口类型设计](#四端口类型设计)
5. [API接口设计](#五api接口设计)
6. [核心功能详细设计](#六核心功能详细设计)
7. [中间件设计](#七中间件设计)
8. [开发计划](#八开发计划)
9. [文件清单](#九文件清单)
10. [部署方案](#十部署方案)
11. [前端架构建议](#十一前端架构建议)
12. [后续扩展建议](#十二后续扩展建议)

---

## 一、项目概述

### 1.1 项目定位

构建一个现代化的SDS（订单管理）平台后端基础框架，支持四个独立端口（用户端、工厂端、管理端、开发端），采用领域驱动设计（DDD）架构，为二次开发提供坚实基础。

### 1.2 核心设计原则：端口隔离

**关键需求**：各端创建的子账号仅能在对应端口登录，实现完全的端口隔离。

| 场景 | 子账号归属 | 可登录端口 | 说明 |
|------|-----------|-----------|------|
| 主账号在用户端创建子账号 | 用户端子账号 | 仅用户端 | 无法登录工厂/管理/开发端 |
| 主账号在工厂端创建子账号 | 工厂端子账号 | 仅工厂端 | 无法登录用户/管理/开发端 |
| 主账号在管理端创建子账号 | 管理端子账号 | 仅管理端 | 无法登录用户/工厂/开发端 |
| 主账号在开发端创建子账号 | 开发端子账号 | 仅开发端 | 无法登录用户/工厂/管理端 |

### 1.3 技术栈选型

| 类别 | 技术选型 | 版本要求 | 说明 |
|------|---------|---------|------|
| Web框架 | FastAPI | ≥0.100 | 高性能异步框架，自动API文档 |
| 数据库 | MongoDB + Motor | ≥5.0 | 异步MongoDB驱动 |
| 数据验证 | Pydantic | ≥2.0 | 数据模型和验证 |
| 认证授权 | PyJWT + python-jose | ≥2.0 | JWT Token管理 |
| 密码加密 | bcrypt | ≥4.0 | 安全的密码哈希 |
| 微信SDK | wechatpy | ≥1.8 | 微信登录集成 |
| 配置管理 | pydantic-settings | ≥2.0 | 环境变量配置 |
| 日志系统 | loguru | ≥0.7 | 美化日志输出 |
| 测试框架 | pytest | ≥7.0 | 单元和集成测试 |
| 代码规范 | ruff + mypy | 最新版 | 代码检查和类型提示 |

### 1.4 核心功能清单

#### 1.4.1 多端口认证体系（端口隔离）

- **统一账号体系**：用户使用同一套账号密码或微信登录所有端口
- **独立Token认证**：每个端口拥有独立的Token认证，互不共享
- **端口访问控制**：用户只能访问被授权的端口
- **子账号端口隔离**：各端创建的子账号仅能在对应端口登录
- **微信登录集成**：支持微信授权登录，自动关联账号

#### 1.4.2 各端口功能说明

**用户端功能**

- 店铺绑定管理（多平台店铺）
- 订单提交给工厂
- 记账功能
- 产品模板设计
- 便捷操作工具
- 用户端子账号管理（仅用户端可用）

**工厂端功能**

- 接收和查看订单
- 产品信息管理
- 生产进度管理
- 多工厂关联（子账号关联多个工厂）
- 工厂信息维护
- 工厂端子账号管理（仅工厂端可用）

**管理端功能**

- 产品模板创建和管理
- 产品详细信息管理
- 全平台订单查看
- 工厂生产信息监控
- 数据预览和统计
- 管理端子账号管理（仅管理端可用）

**开发端功能**

- 账号信息管理
- 账号状态监控
- 异常分析
- 系统操作和调试
- 开发端子账号管理（仅开发端可用）

---

## 二、项目架构设计

### 2.1 领域驱动设计（DDD）分层架构

```
src/
├── domain/                    # 领域层（核心业务逻辑）
│   ├── entities/              # 实体类
│   │   ├── user.py            # 用户实体
│   │   ├── role.py            # 角色实体
│   │   ├── permission.py      # 权限实体
│   │   ├── platform.py        # 平台实体（店铺绑定）
│   │   ├── order.py           # 订单实体
│   │   ├── product.py         # 产品实体
│   │   ├── template.py        # 模板实体
│   │   ├── factory.py         # 工厂实体
│   │   └── subaccount.py      # 子账号实体（端口隔离关键）
│   ├── value_objects/         # 值对象
│   │   ├── email.py           # 邮箱值对象
│   │   ├── password.py        # 密码值对象
│   │   ├── port_type.py       # 端口类型值对象（端口隔离关键）
│   │   └── permission_set.py  # 权限集合
│   ├── aggregates/            # 聚合根
│   │   ├── user_aggregate.py  # 用户聚合根
│   │   └── order_aggregate.py # 订单聚合根
│   ├── repositories/          # 仓储接口（抽象）
│   │   ├── user_repository.py
│   │   ├── order_repository.py
│   │   └── factory_repository.py
│   └── services/              # 领域服务
│       ├── auth_service.py    # 认证领域服务
│       ├── permission_service.py  # 权限服务
│       ├── subaccount_service.py  # 子账号服务（端口隔离）
│       └── factory_service.py # 工厂服务
├── application/               # 应用层（用例编排）
│   ├── use_cases/             # 用例实现
│   │   ├── auth/
│   │   │   ├── login.py       # 登录用例（端口隔离验证）
│   │   │   ├── register.py    # 注册用例
│   │   │   ├── token_refresh.py   # Token刷新
│   │   │   └── port_access.py # 端口访问控制
│   │   ├── user/
│   │   │   ├── create_subaccount.py   # 创建用户端子账号
│   │   │   ├── bind_platform.py   # 绑定平台店铺
│   │   │   └── manage_orders.py   # 订单管理
│   │   ├── factory/
│   │   │   ├── create_subaccount.py   # 创建工厂端子账号
│   │   │   ├── receive_order.py   # 接收订单
│   │   │   └── update_production.py   # 更新生产进度
│   │   ├── admin/
│   │   │   ├── create_subaccount.py   # 创建管理端子账号
│   │   │   ├── manage_template.py    # 模板管理
│   │   │   └── monitor_factory.py    # 工厂监控
│   │   └── dev/
│   │       ├── create_subaccount.py   # 创建开发端子账号
│   │       ├── analyze_account.py    # 账号分析
│   │       └── handle_exception.py   # 异常处理
│   ├── dto/                   # 数据传输对象
│   │   ├── auth_dto.py
│   │   ├── user_dto.py
│   │   ├── order_dto.py
│   │   ├── factory_dto.py
│   │   └── subaccount_dto.py  # 子账号DTO
│   └── services/              # 应用服务
│       ├── user_app_service.py
│       ├── factory_app_service.py
│       ├── admin_app_service.py
│       └── dev_app_service.py
├── infrastructure/            # 基础设施层
│   ├── database/              # 数据库相关
│   │   ├── mongo_client.py    # MongoDB连接
│   │   ├── repositories/      # 仓储实现
│   │   │   ├── user_repository_impl.py
│   │   │   ├── order_repository_impl.py
│   │   │   ├── factory_repository_impl.py
│   │   │   └── subaccount_repository_impl.py
│   │   └── migrations/        # 数据库迁移
│   ├── auth/                  # 认证基础设施
│   │   ├── jwt_handler.py     # JWT处理
│   │   ├── password_handler.py # 密码处理
│   │   ├── wechat_auth.py     # 微信登录
│   │   ├── port_token_manager.py  # 端口Token管理器
│   │   └── subaccount_isolation.py # 子账号端口隔离（关键）
│   ├── cache/                 # 缓存层（可选）
│   └── external/              # 外部服务集成
│       └── wechat_service.py  # 微信服务
├── interfaces/                # 接口层（控制器）
│   ├── api/                   # REST API
│   │   ├── v1/
│   │   │   ├── auth.py        # 认证接口
│   │   │   ├── users.py       # 用户端接口（含子账号管理）
│   │   │   ├── factories.py   # 工厂端接口（含子账号管理）
│   │   │   ├── admin.py       # 管理端接口（含子账号管理）
│   │   │   └── dev.py         # 开发端接口（含子账号管理）
│   │   └── dependencies.py    # 依赖注入
│   ├── middleware/            # 中间件
│   │   ├── auth.py            # 认证中间件
│   │   ├── port_access.py     # 端口访问控制中间件
│   │   ├── subaccount_isolation.py  # 子账号隔离中间件（关键）
│   │   ├── logging.py         # 日志中间件
│   │   └── exception.py       # 异常中间件
│   └── schemas/               # Pydantic模型
│       ├── request/
│       └── response/
├── core/                      # 核心配置
│   ├── config.py              # 应用配置
│   ├── security.py            # 安全相关
│   ├── constants.py           # 常量定义
│   └── port_config.py         # 端口配置
├── common/                    # 公共模块
│   ├── exceptions.py          # 业务异常
│   ├── responses.py           # 统一响应
│   └── utils.py               # 工具函数
└── main.py                    # 应用入口
```

### 2.2 多端口认证架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    统一认证中心                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ 统一账号体系 │  │  微信登录   │  │  密码认证   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       用户池共享                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  用户数据   │  │  角色数据   │  │  权限数据   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    子账号端口隔离层                          │
│  ┌─────────────────┐  ┌─────────────────┐                  │
│  │  用户端子账号    │  │  工厂端子账号    │                  │
│  │  仅用户端登录   │  │  仅工厂端登录   │                  │
│  └─────────────────┘  └─────────────────┘                  │
│  ┌─────────────────┐  ┌─────────────────┐                  │
│  │  管理端子账号    │  │  开发端子账号    │                  │
│  │  仅管理端登录   │  │  仅开发端登录   │                  │
│  └─────────────────┘  └─────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│     用户端       │  │     工厂端       │  │     管理端       │
│   Web端 + Token │  │   Web端 + Token │  │   Web端 + Token │
│   店铺管理       │  │   订单接收       │  │   模板管理       │
│   订单提交       │  │   生产管理       │  │   订单监控       │
│   记账功能       │  │   多工厂关联     │  │   工厂监控       │
└─────────────────┘  └─────────────────┘  └─────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       数据隔离层                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ 用户端数据  │  │ 工厂端数据  │  │ 管理端数据  │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 子账号登录验证流程

**用户端子账号登录用户端（成功）**

```
1. 用户端子账号尝试登录用户端
2. 认证中心查找用户信息
3. 返回 {port_type: "user", user_type: "subaccount"}
4. 验证端口类型匹配 (user == user)
5. 返回用户端Token ✓ 成功
```

**工厂端子账号登录用户端（失败）**

```
1. 工厂端子账号尝试登录用户端
2. 认证中心查找用户信息
3. 返回 {port_type: "factory", user_type: "subaccount"}
4. 验证端口类型匹配 (user != factory)
5. 返回 401 Unauthorized ❌ 子账号无法登录此端口
```

---

## 三、数据库设计

### 3.1 MongoDB集合设计

#### 3.1.1 users用户集合

```json
{
    "_id": ObjectId,
    "username": "string",
    "email": "string",
    "phone": "string",
    "password_hash": "string",
    "wechat_openid": "string",
    "wechat_unionid": "string",
    "user_type": "enum[main, subaccount]",
    "port_type": "enum[user, factory, admin, dev, null]",
    "parent_id": "ObjectId",
    "role_ids": ["ObjectId"],
    "permissions": ["string"],
    "is_active": boolean,
    "is_deleted": boolean,
    "created_at": datetime,
    "updated_at": datetime,
    "last_login_at": datetime,
    "login_count": int
}
```

**端口隔离设计说明**

- **主账号**：`port_type` 为 `null`，可以在所有授权端口登录
- **用户端子账号**：`port_type` 为 `user`，只能在用户端登录
- **工厂端子账号**：`port_type` 为 `factory`，只能在工厂端登录
- **管理端子账号**：`port_type` 为 `admin`，只能在管理端登录
- **开发端子账号**：`port_type` 为 `dev`，只能在开发端登录

#### 3.1.2 roles角色集合

```json
{
    "_id": ObjectId,
    "name": "string",
    "code": "string",
    "description": "string",
    "port_type": "enum[user, factory, admin, dev, null]",
    "permissions": ["string"],
    "is_system": boolean,
    "created_at": datetime,
    "updated_at": datetime
}
```

#### 3.1.3 subaccounts子账号集合

```json
{
    "_id": ObjectId,
    "parent_id": "ObjectId",
    "username": "string",
    "email": "string",
    "user_type": "subaccount",
    "port_type": "enum[user, factory, admin, dev]",
    "assigned_factories": ["ObjectId"],
    "permissions": ["string"],
    "is_active": boolean,
    "created_at": datetime,
    "updated_at": datetime
}
```

**子账号端口隔离设计说明**

- `port_type` 字段为必填，强制指定子账号归属端口
- 创建子账号时必须指定端口类型
- 登录时验证 `port_type` 与请求端口是否匹配

#### 3.1.4 orders订单集合

```json
{
    "_id": ObjectId,
    "order_no": "string",
    "user_id": "ObjectId",
    "factory_ids": ["ObjectId"],
    "platform": "string",
    "platform_order_no": "string",
    "status": "enum[pending, processing, completed, cancelled]",
    "items": [{
        "product_id": "ObjectId",
        "quantity": int,
        "price": decimal,
        "specifications": "object"
    }],
    "total_amount": decimal,
    "notes": "string",
    "created_by_port": "enum[user, admin]",
    "created_at": datetime,
    "updated_at": datetime
}
```

#### 3.1.5 factories工厂集合

```json
{
    "_id": ObjectId,
    "name": "string",
    "code": "string",
    "contact_person": "string",
    "contact_phone": "string",
    "address": "string",
    "owner_user_id": "ObjectId",
    "assigned_subaccount_ids": ["ObjectId"],
    "status": "enum[active, inactive, suspended]",
    "created_at": datetime,
    "updated_at": datetime
}
```

#### 3.1.6 platforms店铺集合

```json
{
    "_id": ObjectId,
    "user_id": "ObjectId",
    "platform_name": "string",
    "platform_type": "string",
    "shop_name": "string",
    "shop_id": "string",
    "api_credentials": "object",
    "is_active": boolean,
    "bound_at": datetime
}
```

#### 3.1.7 templates模板集合

```json
{
    "_id": ObjectId,
    "name": "string",
    "type": "enum[product, design, order]",
    "content": "object",
    "fields": ["string"],
    "is_system": boolean,
    "created_by": "ObjectId",
    "created_at": datetime
}
```

#### 3.1.8 products产品集合

```json
{
    "_id": ObjectId,
    "name": "string",
    "description": "string",
    "specifications": "object",
    "base_price": decimal,
    "template_id": "ObjectId",
    "images": ["string"],
    "created_by": "ObjectId",
    "created_at": datetime
}
```

#### 3.1.9 audit_logs审计日志集合

```json
{
    "_id": ObjectId,
    "user_id": "ObjectId",
    "user_port_type": "enum[user, factory, admin, dev, null]",
    "action": "string",
    "resource_type": "string",
    "resource_id": "ObjectId",
    "details": "object",
    "ip_address": "string",
    "user_agent": "string",
    "created_at": datetime
}
```

### 3.2 索引设计

```javascript
// users集合索引（新增端口类型索引）
db.users.createIndex({ "email": 1 }, { unique: true })
db.users.createIndex({ "phone": 1 })
db.users.createIndex({ "username": 1, "port_type": 1 })
db.users.createIndex({ "wechat_openid": 1 })
db.users.createIndex({ "parent_id": 1 })
db.users.createIndex({ "port_type": 1 })

// subaccounts集合索引
db.subaccounts.createIndex({ "parent_id": 1, "port_type": 1 })
db.subaccounts.createIndex({ "email": 1 })
db.subaccounts.createIndex({ "assigned_factories": 1 })

// roles集合索引
db.roles.createIndex({ "code": 1, "port_type": 1 })

// orders集合索引
db.orders.createIndex({ "order_no": 1 }, { unique: true })
db.orders.createIndex({ "user_id": 1 })
db.orders.createIndex({ "factory_ids": 1 })
db.orders.createIndex({ "created_by_port": 1 })

// audit_logs集合索引
db.audit_logs.createIndex({ "user_id": 1, "user_port_type": 1 })
```

---

## 四、端口类型设计

### 4.1 端口枚举定义

```python
# src/core/constants.py
from enum import Enum
from typing import Literal, Union

PortType = Literal["user", "factory", "admin", "dev"]
PortTypeWithNone = Union[PortType, None]

class PortEnum(str, Enum):
    """端口枚举"""
    USER = "user"
    FACTORY = "factory"
    ADMIN = "admin"
    DEV = "dev"
    
    @classmethod
    def is_valid(cls, value: str) -> bool:
        """检查值是否为有效端口"""
        return value in [cls.USER, cls.FACTORY, cls.ADMIN, cls.DEV]

class UserType(str, Enum):
    """用户类型枚举"""
    MAIN = "main"
    SUBACCOUNT = "subaccount"
```

### 4.2 端口配置

```python
# src/core/port_config.py
from typing import Dict
from pydantic import BaseModel

class PortConfig(BaseModel):
    """端口配置"""
    name: str
    code: str
    description: str
    required_permission: str | None = None
    token_expiry_hours: int = 24
    features: list[str] = []
    subaccount_allowed: bool = True

PORT_CONFIGS: Dict[str, PortConfig] = {
    "user": PortConfig(
        name="用户端",
        code="user",
        description="用户日常管理、订单提交、店铺绑定",
        required_permission="portal:user",
        features=["店铺管理", "订单提交", "记账功能", "模板设计"],
        subaccount_allowed=True
    ),
    "factory": PortConfig(
        name="工厂端",
        code="factory",
        description="接收订单、生产管理、多工厂关联",
        required_permission="portal:factory",
        features=["订单接收", "生产管理", "多工厂关联"],
        subaccount_allowed=True
    ),
    "admin": PortConfig(
        name="管理端",
        code="admin",
        description="模板管理、产品管理、系统监控",
        required_permission="portal:admin",
        features=["模板管理", "产品管理", "订单监控", "工厂监控"],
        subaccount_allowed=True
    ),
    "dev": PortConfig(
        name="开发端",
        code="dev",
        description="账号分析、异常处理、系统调试",
        required_permission="portal:dev",
        features=["账号分析", "异常处理", "系统调试", "权限管理"],
        subaccount_allowed=True
    )
}
```

---

## 五、API接口设计

### 5.1 认证模块

#### 用户端 `/api/v1/user/auth`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/user/auth/register` | 用户注册 | 邮箱/手机号注册 |
| POST | `/user/auth/login` | 用户端登录 | 用户端登录，返回用户端Token |
| POST | `/user/auth/login/wechat` | 用户端微信登录 | 微信授权登录 |
| POST | `/user/auth/token/refresh` | 刷新Token | 刷新用户端Token |
| POST | `/user/auth/logout` | 退出登录 | 用户端Token失效 |

#### 工厂端 `/api/v1/factory/auth`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/factory/auth/login` | 工厂端登录 | 工厂端登录，返回工厂端Token |
| POST | `/factory/auth/login/wechat` | 工厂端微信登录 | 微信授权登录 |
| POST | `/factory/auth/token/refresh` | 刷新Token | 刷新工厂端Token |
| POST | `/factory/auth/logout` | 退出登录 | 工厂端Token失效 |

#### 管理端 `/api/v1/admin/auth`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/admin/auth/login` | 管理端登录 | 管理端登录，返回管理端Token |
| POST | `/admin/auth/token/refresh` | 刷新Token | 刷新管理端Token |
| POST | `/admin/auth/logout` | 退出登录 | 管理端Token失效 |

#### 开发端 `/api/v1/dev/auth`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/dev/auth/login` | 开发端登录 | 开发端登录，返回开发端Token |
| POST | `/dev/auth/token/refresh` | 刷新Token | 刷新开发端Token |
| POST | `/dev/auth/logout` | 退出登录 | 开发端Token失效 |

### 5.2 子账号管理模块（端口隔离）

#### 用户端子账号管理 `/api/v1/user/subaccounts`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/user/subaccounts` | 创建用户端子账号 | 创建后只能在用户端登录 |
| GET | `/user/subaccounts` | 子账号列表 | 获取用户端子账号 |
| GET | `/user/subaccounts/{id}` | 子账号详情 | 获取用户端子账号详情 |
| PUT | `/user/subaccounts/{id}` | 更新子账号 | 修改用户端子账号信息 |
| DELETE | `/user/subaccounts/{id}` | 删除子账号 | 删除用户端子账号 |

#### 工厂端子账号管理 `/api/v1/factory/subaccounts`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/factory/subaccounts` | 创建工厂端子账号 | 创建后只能在工厂端登录 |
| GET | `/factory/subaccounts` | 子账号列表 | 获取工厂端子账号 |
| PUT | `/factory/subaccounts/{id}/factories` | 分配工厂 | 工厂端子账号关联工厂 |

#### 管理端子账号管理 `/api/v1/admin/subaccounts`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/admin/subaccounts` | 创建管理端子账号 | 创建后只能在管理端登录 |
| GET | `/admin/subaccounts` | 子账号列表 | 获取管理端子账号 |

#### 开发端子账号管理 `/api/v1/dev/subaccounts`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/dev/subaccounts` | 创建开发端子账号 | 创建后只能在开发端登录 |
| GET | `/dev/subaccounts` | 子账号列表 | 获取开发端子账号 |

### 5.3 用户端接口 `/api/v1/user/*`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/user/platforms/bind` | 绑定店铺 | 绑定第三方平台店铺 |
| GET | `/user/platforms` | 店铺列表 | 获取已绑定店铺 |
| POST | `/user/orders` | 创建订单 | 提交订单给工厂 |
| GET | `/user/orders` | 订单列表 | 获取用户订单 |
| POST | `/user/ledger` | 记一笔 | 新增账目 |
| GET | `/user/ledger` | 账目列表 | 获取记账记录 |

### 5.4 工厂端接口 `/api/v1/factory/*`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| GET | `/factory/orders` | 订单列表 | 获取分配的订单 |
| PUT | `/factory/orders/{id}/status` | 更新状态 | 更新生产状态 |
| GET | `/factory/production` | 生产进度 | 查看生产进度 |
| GET | `/factory/info` | 工厂信息 | 获取工厂详情 |

### 5.5 管理端接口 `/api/v1/admin/*`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| POST | `/admin/templates` | 创建模板 | 创建产品/设计模板 |
| GET | `/admin/templates` | 模板列表 | 获取所有模板 |
| GET | `/admin/orders` | 全局订单 | 查看所有订单 |
| GET | `/admin/factories` | 工厂列表 | 查看所有工厂 |

### 5.6 开发端接口 `/api/v1/dev/*`

| 方法 | 路径 | 功能 | 说明 |
|------|------|------|------|
| GET | `/dev/accounts` | 账号列表 | 查看所有账号 |
| GET | `/dev/exceptions` | 异常列表 | 查看系统异常 |
| GET | `/dev/metrics` | 系统指标 | 查看系统运行指标 |

---

## 六、核心功能详细设计

### 6.1 子账号端口隔离认证

#### 6.1.1 用户实体（增强端口隔离）

```python
# src/domain/entities/user.py
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field

PortType = Literal["user", "factory", "admin", "dev", None]

class User(BaseModel):
    """用户实体（增强端口隔离支持）"""
    id: Optional[str] = None
    username: str
    email: str
    phone: Optional[str] = None
    password_hash: str
    wechat_openid: Optional[str] = None
    wechat_unionid: Optional[str] = None
    
    # 用户类型和端口类型（端口隔离关键）
    user_type: Literal["main", "subaccount"] = "main"
    port_type: PortType = None
    
    # 关联关系
    parent_id: Optional[str] = None
    role_ids: list[str] = []
    permissions: list[str] = []
    
    # 状态
    is_active: bool = True
    is_deleted: bool = False
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login_at: Optional[datetime] = None
    login_count: int = 0
    
    def can_login_to_port(self, port_type: str) -> bool:
        """
        检查用户是否可以登录指定端口
        
        端口隔离规则：
        - 主账号（user_type=main）：port_type=None，可在授权端口登录
        - 子账号（user_type=subaccount）：port_type有值，仅能在对应端口登录
        """
        if self.user_type == "main":
            return self.has_port_access(port_type)
        
        # 子账号：严格端口匹配
        return self.port_type == port_type
    
    def has_port_access(self, port_type: str) -> bool:
        """检查主账号是否有指定端口的访问权限"""
        return True
```

#### 6.1.2 子账号创建（强制端口类型）

```python
# src/application/use_cases/create_subaccount_use_case.py
from typing import Literal
from src.domain.entities.user import User
from src.common.exceptions import SubaccountCreationError

PortType = Literal["user", "factory", "admin", "dev"]

class CreateSubaccountUseCase:
    """创建子账号用例（端口隔离版）"""
    
    def __init__(
        self,
        user_repository: UserRepository,
        subscription_repository: SubscriptionRepository
    ):
        self.user_repository = user_repository
        self.subscription_repository = subscription_repository
    
    def execute(
        self,
        parent_user: User,
        subaccount_data: dict,
        port_type: PortType
    ) -> User:
        """
        创建子账号
        
        Args:
            parent_user: 主账号
            subaccount_data: 子账号信息
            port_type: 端口类型（强制指定）
        
        Returns:
            创建的子账号
        """
        # 1. 检查子账号数量限制（按端口）
        current_count = self.user_repository.count_subaccounts_by_port(
            parent_user.id, 
            port_type
        )
        subscription = self.subscription_repository.get_by_user_id(parent_user.id)
        
        if current_count >= self._get_limit_for_port(port_type, subscription):
            raise SubaccountCreationError(
                f"当前端口子账号数量已达上限"
            )
        
        # 2. 检查端口是否允许创建子账号
        if not self._can_create_subaccount_for_port(port_type):
            raise SubaccountCreationError(
                f"{port_type}端口不允许创建子账号"
            )
        
        # 3. 创建子账号，强制设置端口类型
        subaccount = User(
            username=subaccount_data['username'],
            email=subaccount_data['email'],
            password_hash=self._hash_password(subaccount_data['password']),
            user_type="subaccount",
            port_type=port_type,  # 强制指定端口类型
            parent_id=parent_user.id,
            permissions=subaccount_data.get('permissions', []),
            role_ids=subaccount_data.get('role_ids', []),
            is_active=True
        )
        
        # 4. 保存子账号
        return self.user_repository.create(subaccount)
    
    def _get_limit_for_port(
        self, 
        port_type: PortType, 
        subscription: Subscription
    ) -> int:
        """获取指定端口的子账号限制"""
        limits = {
            "user": subscription.max_user_subaccounts,
            "factory": subscription.max_factory_subaccounts,
            "admin": subscription.max_admin_subaccounts,
            "dev": subscription.max_dev_subaccounts
        }
        return limits.get(port_type, 0)
```

#### 6.1.3 登录端口验证（核心隔离逻辑）

```python
# src/infrastructure/auth/subaccount_isolation.py
from src.common.exceptions import AuthenticationError

class SubaccountIsolation:
    """子账号端口隔离服务"""
    
    @staticmethod
    def validate_port_access(user: User, requested_port: str) -> bool:
        """
        验证用户是否可以登录指定端口
        
        核心隔离逻辑：
        1. 子账号的port_type必须与请求端口完全匹配
        2. 主账号的port_access权限决定可访问端口
        """
        if user is None:
            raise AuthenticationError("用户不存在")
        
        if not user.is_active:
            raise AuthenticationError("用户已被禁用")
        
        if user.is_deleted:
            raise AuthenticationError("用户已删除")
        
        # 端口隔离核心检查
        if user.user_type == "subaccount":
            return SubaccountIsolation._check_subaccount_port(user, requested_port)
        else:
            return SubaccountIsolation._check_main_account_port(user, requested_port)
    
    @staticmethod
    def _check_subaccount_port(user: User, requested_port: str) -> bool:
        """
        检查子账号的端口访问权限
        
        规则：子账号的port_type必须与请求端口完全匹配
        """
        if user.port_type is None:
            raise AuthenticationError("子账号端口配置异常")
        
        if user.port_type != requested_port:
            raise AuthenticationError(
                f"该子账号属于{user.port_type}端口，无法登录{requested_port}端口"
            )
        
        return True
    
    @staticmethod
    def _check_main_account_port(user: User, requested_port: str) -> bool:
        """
        检查主账号的端口访问权限
        
        规则：根据port_access配置检查权限
        """
        port_access = getattr(user, 'port_access', {})
        
        if not port_access:
            return True
        
        has_access = port_access.get(requested_port, False)
        if not has_access:
            raise AuthenticationError(f"该账号没有{requested_port}端口的访问权限")
        
        return True
```

### 6.2 多端口Token认证

#### JWT Token负载（端口隔离版）

```json
{
    "sub": "user_id",
    "type": "access",
    "port_type": "factory",
    "user_type": "subaccount",
    "parent_user_id": "user_id",
    "role_codes": ["factory_worker"],
    "permissions": ["order:read", "order:update"],
    "exp": 1714032000,
    "iat": 1713945600
}
```

#### 多端口登录响应

```python
from pydantic import BaseModel
from typing import Dict

class PortToken(BaseModel):
    """端口Token信息"""
    port_type: str
    access_token: str
    refresh_token: str
    expires_in: int
    token_type: str = "Bearer"

class MultiPortLoginResponse(BaseModel):
    """多端口登录响应"""
    user_id: str
    username: str
    email: str
    user_type: str
    port_type: str | None = None
    available_ports: Dict[str, PortToken]
    accessible_port_list: list[str]
```

### 6.3 子账号工厂关联（端口隔离版）

```python
# src/domain/services/subaccount_factory_service.py
from src.common.exceptions import AuthorizationError

class SubaccountFactoryService:
    """子账号工厂关联服务（端口隔离版）"""
    
    @staticmethod
    def validate_factory_access(
        subaccount: User,
        factory_id: str,
        factory_repository: FactoryRepository
    ) -> bool:
        """
        验证子账号是否有权访问指定工厂
        
        端口隔离规则：
        - 只有工厂端子账号可以关联工厂
        - 子账号只能访问分配的工厂
        """
        # 1. 检查是否是工厂端子账号
        if subaccount.port_type != "factory":
            raise AuthorizationError(
                "只有工厂端子账号可以操作工厂"
            )
        
        # 2. 检查工厂是否在分配列表中
        if factory_id not in subaccount.assigned_factories:
            raise AuthorizationError(
                "该子账号未被分配到此工厂"
            )
        
        return True
    
    @staticmethod
    def filter_orders_by_factory_access(
        orders: list[Order],
        subaccount: User
    ) -> list[Order]:
        """
        根据子账号的工厂权限过滤订单
        """
        if subaccount.port_type != "factory":
            return orders
        
        allowed_factory_ids = set(subaccount.assigned_factories)
        return [
            order for order in orders 
            if set(order.factory_ids) & allowed_factory_ids
        ]
```

### 6.4 数据隔离策略（端口隔离版）

```python
# src/application/services/data_isolation_service.py
from abc import ABC, abstractmethod
from src.domain.entities.user import User

class DataIsolationStrategy(ABC):
    """数据隔离策略（端口隔离版）"""
    
    @abstractmethod
    def get_filter(self, user: User, collection: str) -> dict:
        """返回数据过滤条件"""
        pass

class PortBasedIsolation(DataIsolationStrategy):
    """基于端口的数据隔离"""
    
    def get_filter(self, user: User, collection: str) -> dict:
        """根据用户端口类型返回过滤条件"""
        if user.user_type == "subaccount":
            return self._get_subaccount_filter(user, collection)
        else:
            return self._get_main_account_filter(user, collection)
    
    def _get_subaccount_filter(self, user: User, collection: str) -> dict:
        """子账号的数据过滤（严格端口隔离）"""
        port_type = user.port_type
        
        if collection == "orders":
            return {
                "$or": [
                    {"port_type": port_type},
                    {"assigned_factory_id": {"$in": user.assigned_factories}}
                ]
            }
        elif collection == "factories":
            if port_type != "factory":
                return {"_id": None}
            return {"_id": {"$in": user.assigned_factories}}
        elif collection == "subaccounts":
            return {"port_type": port_type, "parent_id": user.parent_id}
        
        return {"user_id": user.id}
    
    def _get_main_account_filter(self, user: User, collection: str) -> dict:
        """主账号的数据过滤"""
        if collection == "subaccounts":
            return {"parent_id": user.id}
        elif collection == "orders":
            return {"user_id": user.id}
        elif collection == "factories":
            return {"owner_user_id": user.id}
        
        return {"user_id": user.id}
```

---

## 七、中间件设计

### 7.1 子账号隔离中间件

```python
# src/interfaces/middleware/subaccount_isolation.py
from fastapi import Request, HTTPException
from src.infrastructure.auth.subaccount_isolation import SubaccountIsolation
from src.interfaces.dependencies import get_current_user

class SubaccountIsolationMiddleware:
    """子账号端口隔离中间件"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        request = Request(scope)
        
        # 从路径提取端口类型
        port_type = self._extract_port_type(request.url.path)
        
        if port_type is None:
            await self.app(scope, receive, send)
            return
        
        try:
            user = await get_current_user(request)
            SubaccountIsolation.validate_port_access(user, port_type)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=401, detail=str(e))
        
        await self.app(scope, receive, send)
    
    def _extract_port_type(self, path: str) -> str | None:
        """从请求路径提取端口类型"""
        port_prefixes = ["/user/", "/factory/", "/admin/", "/dev/"]
        
        for prefix in port_prefixes:
            if path.startswith(prefix):
                return prefix.replace("/", "")
        
        return None
```

### 7.2 认证中间件（增强版）

```python
# src/interfaces/middleware/auth.py
from fastapi import Request, HTTPException, Depends
from src.interfaces.dependencies import get_current_user

async def verify_port_token(
    request: Request,
    current_user = Depends(get_current_user)
) -> User:
    """
    验证用户Token和端口访问权限
    
    增强功能：
    - 验证Token中的port_type与请求端口匹配
    - 对于子账号，严格验证port_type
    """
    port_type = _get_port_from_path(request.url.path)
    
    if port_type is None:
        return current_user
    
    token_port_type = getattr(current_user, 'port_type', None)
    
    # 主账号：验证port_access权限
    if current_user.user_type == "main":
        if not _has_port_access(current_user, port_type):
            raise HTTPException(
                status_code=403,
                detail=f"没有{port_type}端口的访问权限"
            )
    
    # 子账号：严格匹配port_type
    else:
        if token_port_type != port_type:
            raise HTTPException(
                status_code=403,
                detail=f"该子账号属于{token_port_type}端口，无法访问{port_type}端口"
            )
    
    return current_user

def _get_port_from_path(path: str) -> str | None:
    """从路径获取端口类型"""
    if path.startswith("/user/"):
        return "user"
    elif path.startswith("/factory/"):
        return "factory"
    elif path.startswith("/admin/"):
        return "admin"
    elif path.startswith("/dev/"):
        return "dev"
    return None
```

---

## 八、开发计划

### 阶段一：项目基础搭建（3-4天）

#### 1.1 环境配置和项目初始化

- [ ] 创建虚拟环境和依赖文件
- [ ] 配置PyCharm/VSCode开发环境
- [ ] 设置pre-commit hooks代码规范
- [ ] 配置loguru日志系统

#### 1.2 项目结构搭建

- [ ] 创建DDD分层目录结构
- [ ] 配置pydantic-settings环境变量
- [ ] 创建基础配置文件config.yaml
- [ ] 实现MongoDB异步连接（Motor）

#### 1.3 核心配置模块

- [ ] 实现应用配置类
- [ ] 实现安全配置（密钥管理）
- [ ] 实现端口配置（PORT_CONFIGS）
- [ ] 实现JWT配置（过期时间、密钥）

### 阶段二：领域层开发（5-6天）

#### 2.1 实体类设计

- [ ] 实现User实体（增强port_type支持）
- [ ] 实现Role实体（增强port_type支持）
- [ ] 实现Permission实体
- [ ] 实现Subaccount实体（强制port_type）
- [ ] 实现Order实体
- [ ] 实现Factory实体
- [ ] 实现Platform实体
- [ ] 实现Template实体
- [ ] 实现Product实体
- [ ] 实现值对象（Email, Password, PortType）

#### 2.2 领域服务

- [ ] 实现PasswordHashService
- [ ] 实现PermissionCheckService
- [ ] 实现PortAccessService
- [ ] 实现SubaccountService（端口隔离核心）
- [ ] 实现SubaccountFactoryService
- [ ] 实现UserAggregate

#### 2.3 仓储接口定义

- [ ] 定义UserRepository接口
- [ ] 定义OrderRepository接口
- [ ] 定义FactoryRepository接口
- [ ] 定义其他仓储接口

### 阶段三：基础设施层开发（5-6天）

#### 3.1 数据库实现

- [ ] 实现UserRepositoryImpl
- [ ] 实现OrderRepositoryImpl
- [ ] 实现FactoryRepositoryImpl
- [ ] 实现SubaccountRepositoryImpl
- [ ] 实现索引创建脚本
- [ ] 实现基础数据初始化

#### 3.2 认证基础设施

- [ ] 实现JWT Token生成和验证（支持端口）
- [ ] 实现PasswordHandler（bcrypt）
- [ ] 实现WeChatAuth
- [ ] 实现PortTokenManager
- [ ] 实现SubaccountIsolation（端口隔离核心）
- [ ] 实现Token刷新机制

#### 3.3 异常处理

- [ ] 定义业务异常类
- [ ] 实现全局异常处理器
- [ ] 统一错误响应格式

### 阶段四：应用层开发（4-5天）

#### 4.1 用例实现

- [ ] 实现RegisterUseCase
- [ ] 实现LoginUseCase（多端口Token+端口隔离）
- [ ] 实现TokenRefreshUseCase
- [ ] 实现CreateSubaccountUseCase（强制port_type）
- [ ] 实现CreateFactorySubaccountUseCase
- [ ] 实现CreateAdminSubaccountUseCase
- [ ] 实现CreateDevSubaccountUseCase
- [ ] 实现AssignFactoryToSubaccountUseCase

#### 4.2 DTO定义

- [ ] 定义AuthDTO（认证相关）
- [ ] 定义UserDTO（用户端相关）
- [ ] 定义FactoryDTO（工厂端相关）
- [ ] 定义AdminDTO（管理端相关）
- [ ] 定义DevDTO（开发端相关）
- [ ] 定义SubaccountDTO（子账号相关）

### 阶段五：接口层开发（5-6天）

#### 5.1 API路由实现

- [ ] 实现认证API（各端口独立auth）
- [ ] 实现用户端API（/user/*）
- [ ] 实现工厂端API（/factory/*）
- [ ] 实现管理端API（/admin/*）
- [ ] 实现开发端API（/dev/*）

#### 5.2 中间件实现

- [ ] 实现认证中间件
- [ ] 实现SubaccountIsolationMiddleware（端口隔离）
- [ ] 实现PortAccessMiddleware
- [ ] 实现权限验证中间件
- [ ] 实现请求日志中间件
- [ ] 实现CORS中间件

#### 5.3 依赖注入配置

- [ ] 配置FastAPI依赖注入
- [ ] 实现get_current_user依赖
- [ ] 实现check_port_access依赖
- [ ] 实现check_permission依赖

### 阶段六：测试和文档（3-4天）

#### 6.1 测试用例

- [ ] 编写单元测试（核心业务逻辑）
- [ ] 编写集成测试（API接口）
- [ ] 编写认证流程测试（多端口+端口隔离）
- [ ] 编写权限控制测试

#### 6.2 API文档

- [ ] 完善FastAPI自动文档
- [ ] 编写README.md
- [ ] 编写API接口文档
- [ ] 编写架构设计文档

---

## 九、文件清单

### 9.1 配置文件

| 文件 | 说明 |
|------|------|
| `pyproject.toml` | Poetry依赖管理 |
| `.env.example` | 环境变量示例 |
| `config.yaml` | 应用配置 |
| `requirements.txt` | 依赖列表 |

### 9.2 核心文件

| 文件路径 | 说明 |
|----------|------|
| `src/main.py` | 应用入口 |
| `src/core/config.py` | 配置类 |
| `src/core/port_config.py` | 端口配置 |
| `src/core/constants.py` | 常量定义（含PortType） |
| `src/core/security.py` | 安全相关 |

### 9.3 领域层文件

| 文件路径 | 说明 |
|----------|------|
| `src/domain/entities/user.py` | 用户实体（端口隔离） |
| `src/domain/entities/subaccount.py` | 子账号实体 |
| `src/domain/services/subaccount_service.py` | 子账号服务（端口隔离核心） |
| `src/domain/services/subaccount_factory_service.py` | 子账号工厂服务 |
| `src/domain/repositories/user_repository.py` | 用户仓储接口 |

### 9.4 基础设施层文件

| 文件路径 | 说明 |
|----------|------|
| `src/infrastructure/auth/subaccount_isolation.py` | 子账号隔离服务（核心） |
| `src/infrastructure/auth/port_token_manager.py` | 端口Token管理 |
| `src/infrastructure/database/repositories/user_repository_impl.py` | 用户仓储实现 |
| `src/infrastructure/database/repositories/subaccount_repository_impl.py` | 子账号仓储实现 |

### 9.5 接口层文件

| 文件路径 | 说明 |
|----------|------|
| `src/interfaces/middleware/subaccount_isolation.py` | 子账号隔离中间件（关键） |
| `src/interfaces/api/v1/auth/*.py` | 各端口认证API |
| `src/interfaces/api/v1/users.py` | 用户端API（含子账号管理） |
| `src/interfaces/api/v1/factories.py` | 工厂端API（含子账号管理） |
| `src/interfaces/api/v1/admin.py` | 管理端API（含子账号管理） |
| `src/interfaces/api/v1/dev.py` | 开发端API（含子账号管理） |

---

## 十、部署方案

### 10.1 开发环境

```bash
# 使用uv包管理器
uv venv
source .venv/bin/activate
uv pip install -e .

# 运行服务
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 10.2 Docker部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

COPY src/ ./src/

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 10.3 Docker Compose

```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongo:27017
    depends_on:
      - mongo
    networks:
      - backend

  mongo:
    image: mongo:5
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
    networks:
      - backend

networks:
  backend:

volumes:
  mongo_data:
```

---

## 十一、前端架构建议

### 11.1 多前端独立认证模式

由于Token不共享且子账号端口隔离，建议采用以下模式：

```
┌─────────────────────────────────────────────────────────────────┐
│                    多前端独立认证架构                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │   用户端     │  │   工厂端     │  │   管理端     │  │  开发端  │ │
│  │   前端      │  │   前端      │  │   前端      │  │  前端   │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └────┬────┘ │
│         │                │                │               │     │
│         │                │                │               │     │
│    ┌────┴────┐      ┌────┴────┐      ┌────┴────┐     ┌────┴────┐│
│    │登录用户端 │      │登录工厂端 │      │登录管理端 │     │登录开发端 ││
│    │API      │      │API      │      │API      │     │API     ││
│    └─────────┘      └─────────┘      └─────────┘     └────────┘│
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐│
│  │                    后端统一API                               ││
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     ││
│  │  │ 用户端子账号   │  │ 工厂端子账号   │  │ 管理端子账号   │     ││
│  │  │ port=user   │  │ port=factory │  │ port=admin  │     ││
│  │  │ 仅用户端登录  │  │ 仅工厂端登录  │  │ 仅管理端登录  │     ││
│  │  └──────────────┘  └──────────────┘  └──────────────┘     ││
│  └────────────────────────────────────────────────────────────┘│
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 11.2 前端技术栈建议

| 端口 | 推荐技术 | 说明 |
|------|---------|------|
| 用户端 | Vue 3 + Element Plus | 复杂业务场景，组件丰富 |
| 工厂端 | Vue 3 + Element Plus | 简洁操作界面，响应式设计 |
| 管理端 | Vue 3 + Element Plus | 数据可视化，表格操作 |
| 开发端 | Vue 3 + 自定义UI | 专业工具界面 |

### 11.3 前端集成建议

1. **独立登录页**：每个前端有独立的登录界面
2. **本地Token存储**：每个前端独立存储Token
3. **端口绑定**：登录时明确指定端口
4. **子账号提示**：登录失败时提示端口不匹配
5. **权限动态加载**：前端根据用户权限动态显示功能

---

## 十二、后续扩展建议

1. **缓存层**：集成Redis提升性能（端口Token缓存）
2. **消息队列**：使用Celery处理异步任务
3. **文件存储**：集成OSS/S3文件服务
4. **API版本控制**：支持多版本API
5. **限流保护**：实现请求频率限制（端口级别）
6. **链路追踪**：集成Jaeger/OpenTelemetry
7. **监控告警**：集成Prometheus + Grafana
8. **WebSocket**：支持实时通知
9. **多租户**：支持多租户架构

---

## 附录A：端口隔离核心设计总结

| 需求 | 实现方式 |
|------|---------|
| 子账号仅能在创建端口登录 | User.port_type字段 + 登录时严格验证 |
| 各端口子账号数据隔离 | 数据查询时过滤port_type |
| 子账号创建时指定端口 | CreateSubaccountUseCase.port_type参数 |
| 主账号可访问授权端口 | User.port_access权限配置 |
| 工厂端子账号关联工厂 | Subaccount.assigned_factories字段 |

## 附录B：关键代码文件对应表

| 功能 | 文件路径 |
|------|---------|
| 子账号隔离验证 | `src/infrastructure/auth/subaccount_isolation.py` |
| 子账号隔离中间件 | `src/interfaces/middleware/subaccount_isolation.py` |
| 子账号创建用例 | `src/application/use_cases/create_subaccount_use_case.py` |
| 用户实体（端口隔离） | `src/domain/entities/user.py` |
| 端口配置 | `src/core/port_config.py` |

---

## 文档修订记录

| 版本 | 日期 | 修订内容 | 作者 |
|------|------|---------|------|
| v1.0 | 2026年1月 | 初始版本，完成基础框架设计 | 开发团队 |

---

**文档结束**

