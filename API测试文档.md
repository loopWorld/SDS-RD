# SDS平台后端API测试文档

## 📋 测试概述

本文档提供SDS平台后端API的测试方法和示例，帮助开发者和测试人员验证系统功能。

**服务地址**: http://localhost:8000
**API文档**: http://localhost:8000/docs
**健康检查**: http://localhost:8000/health

---

## 🧪 测试环境准备

### 1. 启动服务

```bash
# 激活conda环境
conda activate sds-backend

# 进入项目目录
cd /home/cc/CODE/Project/RD

# 启动服务
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 测试工具

推荐使用以下工具进行测试：
- **Postman**: 图形化API测试工具
- **curl**: 命令行测试工具
- **httpx**: Python HTTP客户端

### 3. 准备MongoDB

确保MongoDB服务已启动：

```bash
# Linux
sudo systemctl start mongod

# macOS (Homebrew)
brew services start mongodb-community

# 验证连接
mongosh --host localhost --port 27017
```

---

## 🔐 认证模块测试

### 1. 用户注册

**接口**: `POST /api/v1/auth/register`

**请求参数**:
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "Test123456",
  "confirm_password": "Test123456"
}
```

**curl测试**:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "Test123456",
    "confirm_password": "Test123456"
  }'
```

**预期响应** (201 Created):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user_id": "507f1f77bcf86cd799439011",
    "username": "testuser",
    "email": "test@example.com"
  }
}
```

**测试要点**:
- [ ] 必填字段验证
- [ ] 邮箱格式验证
- [ ] 密码长度验证
- [ ] 两次密码一致性验证
- [ ] 重复邮箱检测
- [ ] 重复用户名检测

---

### 2. 用户登录

**接口**: `POST /api/v1/auth/login`

**请求参数**:
```json
{
  "email": "test@example.com",
  "password": "Test123456",
  "port_type": "user"
}
```

**curl测试**:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test123456",
    "port_type": "user"
  }'
```

**预期响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user_id": "507f1f77bcf86cd799439011",
    "username": "testuser",
    "email": "test@example.com",
    "user_type": "main",
    "port_type": null,
    "token": {
      "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "token_type": "Bearer",
      "expires_in": 86400,
      "port_type": "user"
    }
  }
}
```

**测试要点**:
- [ ] 正确账号密码登录
- [ ] 错误密码登录
- [ ] 不存在账号登录
- [ ] 端口隔离验证
- [ ] Token生成验证

---

### 3. 获取当前用户信息

**接口**: `GET /api/v1/auth/me`

**请求头**:
```
Authorization: Bearer <access_token>
```

**curl测试**:
```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer <your_access_token>"
```

**预期响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": "507f1f77bcf86cd799439011",
    "username": "testuser",
    "email": "test@example.com",
    "user_type": "main",
    "port_type": null,
    "permissions": [],
    "is_active": true
  }
}
```

**测试要点**:
- [ ] 带有效Token请求
- [ ] 带无效Token请求
- [ ] 无Token请求
- [ ] Token过期验证

---

### 4. 刷新Token

**接口**: `POST /api/v1/auth/token/refresh`

**请求参数**:
```json
{
  "refresh_token": "<refresh_token>",
  "port_type": "user"
}
```

**curl测试**:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/token/refresh" \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "<your_refresh_token>",
    "port_type": "user"
  }'
```

**测试要点**:
- [ ] 有效刷新Token
- [ ] 无效刷新Token
- [ ] 端口类型验证

---

### 5. 退出登录

**接口**: `POST /api/v1/auth/logout`

**请求头**:
```
Authorization: Bearer <access_token>
```

**curl测试**:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/logout" \
  -H "Authorization: Bearer <your_access_token>"
```

---

## 👥 子账号管理测试

> **前提**: 登录主账号，获取Token

### 1. 创建用户端子账号

**接口**: `POST /api/v1/user/subaccounts`

**请求头**:
```
Authorization: Bearer <access_token>
```

**请求参数**:
```json
{
  "username": "user_sub1",
  "email": "user_sub1@example.com",
  "password": "Sub123456",
  "port_type": "user",
  "permissions": ["order:read", "order:create"]
}
```

**curl测试**:
```bash
curl -X POST "http://localhost:8000/api/v1/user/subaccounts" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <main_account_token>" \
  -d '{
    "username": "user_sub1",
    "email": "user_sub1@example.com",
    "password": "Sub123456",
    "port_type": "user",
    "permissions": ["order:read", "order:create"]
  }'
```

**预期响应** (201 Created):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": "507f1f77bcf86cd799439022",
    "username": "user_sub1",
    "email": "user_sub1@example.com",
    "port_type": "user"
  }
}
```

**测试要点**:
- [ ] 创建用户端子账号
- [ ] 子账号登录用户端（应该成功）
- [ ] 子账号登录工厂端（应该失败 - 端口隔离）

---

### 2. 创建工厂端子账号

**接口**: `POST /api/v1/factory/subaccounts`

**请求参数**:
```json
{
  "username": "factory_sub1",
  "email": "factory_sub1@example.com",
  "password": "Sub123456",
  "port_type": "factory",
  "permissions": ["order:read"],
  "assigned_factories": []
}
```

**curl测试**:
```bash
curl -X POST "http://localhost:8000/api/v1/factory/subaccounts" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <main_account_token>" \
  -d '{
    "username": "factory_sub1",
    "email": "factory_sub1@example.com",
    "password": "Sub123456",
    "port_type": "factory",
    "permissions": ["order:read"]
  }'
```

**测试要点**:
- [ ] 创建工厂端子账号
- [ ] 验证工厂端子账号只能登录工厂端

---

### 3. 端口隔离测试

**测试场景**: 验证子账号只能在其归属端口登录

| 子账号类型 | 登录用户端 | 登录工厂端 | 登录管理端 | 登录开发端 |
|-----------|----------|----------|----------|----------|
| 用户端子账号 | ✅ 成功 | ❌ 失败 | ❌ 失败 | ❌ 失败 |
| 工厂端子账号 | ❌ 失败 | ✅ 成功 | ❌ 失败 | ❌ 失败 |
| 管理端子账号 | ❌ 失败 | ❌ 失败 | ✅ 成功 | ❌ 失败 |
| 开发端子账号 | ❌ 失败 | ❌ 失败 | ❌ 失败 | ✅ 成功 |

**测试命令**:
```bash
# 用户端子账号尝试登录工厂端（应该失败）
curl -X POST "http://localhost:8000/api/v1/factory/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user_sub1@example.com",
    "password": "Sub123456",
    "port_type": "factory"
  }'
```

**预期错误响应** (403 Forbidden):
```json
{
  "code": "AUTH_ERROR",
  "message": "该子账号属于user端口，无法登录factory端口",
  "details": {
    "user_port": "user",
    "requested_port": "factory"
  }
}
```

---

### 4. 获取子账号列表

**接口**: `GET /api/v1/user/subaccounts`

**curl测试**:
```bash
curl -X GET "http://localhost:8000/api/v1/user/subaccounts" \
  -H "Authorization: Bearer <main_account_token>"
```

---

### 5. 获取子账号详情

**接口**: `GET /api/v1/user/subaccounts/{subaccount_id}`

**curl测试**:
```bash
curl -X GET "http://localhost:8000/api/v1/user/subaccounts/507f1f77bcf86cd799439022" \
  -H "Authorization: Bearer <main_account_token>"
```

---

### 6. 更新子账号

**接口**: `PUT /api/v1/user/subaccounts/{subaccount_id}`

**请求参数**:
```json
{
  "permissions": ["order:read", "order:create", "order:update"],
  "is_active": true
}
```

**curl测试**:
```bash
curl -X PUT "http://localhost:8000/api/v1/user/subaccounts/507f1f77bcf86cd799439022" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <main_account_token>" \
  -d '{
    "permissions": ["order:read", "order:create", "order:update"],
    "is_active": true
  }'
```

---

### 7. 删除子账号

**接口**: `DELETE /api/v1/user/subaccounts/{subaccount_id}`

**curl测试**:
```bash
curl -X DELETE "http://localhost:8000/api/v1/user/subaccounts/507f1f77bcf86cd799439022" \
  -H "Authorization: Bearer <main_account_token>"
```

---

## 📊 端口访问测试矩阵

### 主账号访问权限

| 功能 | 用户端 | 工厂端 | 管理端 | 开发端 |
|-----|-------|-------|-------|-------|
| 登录 | ✅ | ✅ | ❌ | ❌ |
| 查看自己的子账号 | ✅ | ✅ | ❌ | ❌ |
| 创建用户端子账号 | ✅ | ❌ | ❌ | ❌ |
| 创建工厂端子账号 | ❌ | ✅ | ❌ | ❌ |
| 创建管理端子账号 | ❌ | ❌ | ✅ | ❌ |
| 创建开发端子账号 | ❌ | ❌ | ❌ | ✅ |

### 子账号访问权限

| 功能 | 用户端子账号 | 工厂端子账号 | 管理端子账号 | 开发端子账号 |
|-----|------------|------------|------------|------------|
| 登录用户端 | ✅ | ❌ | ❌ | ❌ |
| 登录工厂端 | ❌ | ✅ | ❌ | ❌ |
| 登录管理端 | ❌ | ❌ | ✅ | ❌ |
| 登录开发端 | ❌ | ❌ | ❌ | ✅ |
| 访问自己端口数据 | ✅ | ✅ | ✅ | ✅ |

---

## 🧩 功能模块测试

### 1. 健康检查

```bash
curl http://localhost:8000/health
```

**预期响应**:
```json
{
  "status": "healthy",
  "service": "SDS Platform Backend",
  "version": "1.0.0"
}
```

---

### 2. 店铺管理（用户端）

```bash
# 绑定店铺
curl -X POST "http://localhost:8000/api/v1/user/platforms/bind" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"platform_name": "temu", "shop_id": "shop123"}'

# 获取店铺列表
curl -X GET "http://localhost:8000/api/v1/user/platforms" \
  -H "Authorization: Bearer <token>"
```

---

### 3. 订单管理（用户端）

```bash
# 创建订单
curl -X POST "http://localhost:8000/api/v1/user/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"items": [{"product_id": "prod1", "quantity": 10}]}'

# 获取订单列表
curl -X GET "http://localhost:8000/api/v1/user/orders" \
  -H "Authorization: Bearer <token>"
```

---

### 4. 工厂端订单

```bash
# 获取分配给自己的订单
curl -X GET "http://localhost:8000/api/v1/factory/orders" \
  -H "Authorization: Bearer <factory_token>"

# 更新订单状态
curl -X PUT "http://localhost:8000/api/v1/factory/orders/{order_id}/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <factory_token>" \
  -d '{"status": "processing"}'
```

---

### 5. 管理端功能

```bash
# 获取所有模板
curl -X GET "http://localhost:8000/api/v1/admin/templates" \
  -H "Authorization: Bearer <admin_token>"

# 获取所有订单
curl -X GET "http://localhost:8000/api/v1/admin/orders" \
  -H "Authorization: Bearer <admin_token>"

# 获取所有工厂
curl -X GET "http://localhost:8000/api/v1/admin/factories" \
  -H "Authorization: Bearer <admin_token>"
```

---

### 6. 开发端功能

```bash
# 获取所有账号
curl -X GET "http://localhost:8000/api/v1/dev/accounts" \
  -H "Authorization: Bearer <dev_token>"

# 获取系统异常
curl -X GET "http://localhost:8000/api/v1/dev/exceptions" \
  -H "Authorization: Bearer <dev_token>"

# 获取系统指标
curl -X GET "http://localhost:8000/api/v1/dev/metrics" \
  -H "Authorization: Bearer <dev_token>"
```

---

## ⚠️ 错误响应格式

所有错误响应遵循统一格式：

```json
{
  "code": 1001,
  "message": "错误信息描述",
  "details": {
    "field": "具体错误字段",
    "value": "错误值"
  }
}
```

### 常见错误码

| 错误码 | 说明 |
|-------|------|
| 0 | 成功 |
| 1 | 通用错误 |
| 1001 | 数据验证错误 |
| 1002 | 认证错误 |
| 1003 | 权限错误 |
| 1004 | 资源不存在 |
| 1005 | 资源冲突 |
| 1006 | 请求频率限制 |
| 5000 | 服务器内部错误 |

---

## 🛠️ 自动化测试脚本

### Python测试脚本

创建 `test_api.py`:

```python
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"

async def test_auth():
    """测试认证功能"""
    async with httpx.AsyncClient() as client:
        # 1. 注册
        print("1. 测试用户注册...")
        register_response = await client.post(
            f"{BASE_URL}/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456"
            }
        )
        print(f"注册响应: {register_response.status_code}")
        
        # 2. 登录
        print("\n2. 测试用户登录...")
        login_response = await client.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "Test123456",
                "port_type": "user"
            }
        )
        print(f"登录响应: {login_response.status_code}")
        token = login_response.json()["data"]["token"]["access_token"]
        print(f"获取Token: {token[:50]}...")
        
        # 3. 获取用户信息
        print("\n3. 测试获取用户信息...")
        me_response = await client.get(
            f"{BASE_URL}/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"用户信息: {me_response.json()}")
        
        return token

async def test_subaccount(token):
    """测试子账号功能"""
    async with httpx.AsyncClient() as client:
        # 1. 创建用户端子账号
        print("\n4. 测试创建子账号...")
        create_response = await client.post(
            f"{BASE_URL}/api/v1/user/subaccounts",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "username": "sub1",
                "email": "sub1@example.com",
                "password": "Sub123456",
                "port_type": "user"
            }
        )
        print(f"创建子账号响应: {create_response.status_code}")
        sub_id = create_response.json()["data"]["id"]
        
        # 2. 获取子账号列表
        print("\n5. 测试获取子账号列表...")
        list_response = await client.get(
            f"{BASE_URL}/api/v1/user/subaccounts",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"子账号列表: {list_response.json()}")

async def main():
    print("=== SDS平台API测试 ===\n")
    
    # 测试认证
    token = await test_auth()
    
    # 测试子账号
    await test_subaccount(token)
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    asyncio.run(main())
```

**运行测试**:
```bash
python test_api.py
```

---

## 📝 测试清单

### 基础功能测试

- [ ] 用户注册
- [ ] 用户登录（用户端）
- [ ] 用户登录（工厂端）
- [ ] Token刷新
- [ ] 获取当前用户信息
- [ ] 退出登录

### 子账号测试

- [ ] 创建用户端子账号
- [ ] 创建工厂端子账号
- [ ] 创建管理端子账号
- [ ] 创建开发端子账号
- [ ] 获取子账号列表
- [ ] 获取子账号详情
- [ ] 更新子账号信息
- [ ] 删除子账号

### 端口隔离测试

- [ ] 用户端子账号登录用户端（成功）
- [ ] 用户端子账号登录工厂端（失败）
- [ ] 工厂端子账号登录工厂端（成功）
- [ ] 工厂端子账号登录用户端（失败）
- [ ] 管理端子账号登录管理端（成功）
- [ ] 开发端子账号登录开发端（成功）

### 错误处理测试

- [ ] 无效邮箱格式
- [ ] 密码长度不足
- [ ] 两次密码不一致
- [ ] 重复邮箱注册
- [ ] 错误密码登录
- [ ] 无效Token访问
- [ ] 越权访问其他端口

---

## 📚 附录

### A. 端口类型

| 端口类型 | 代码 | 描述 |
|---------|------|------|
| 用户端 | user | 普通用户管理 |
| 工厂端 | factory | 工厂生产管理 |
| 管理端 | admin | 系统管理 |
| 开发端 | dev | 开发调试 |

### B. 用户类型

| 用户类型 | 代码 | 说明 |
|---------|------|------|
| 主账号 | main | 账号所有者 |
| 子账号 | subaccount | 附属账号 |

### C. 订单状态

| 状态 | 代码 | 说明 |
|-----|------|------|
| 待处理 | pending | 订单已创建，等待处理 |
| 处理中 | processing | 正在处理 |
| 已完成 | completed | 处理完成 |
| 已取消 | cancelled | 已取消 |

---

**文档版本**: 1.0.0
**创建日期**: 2026年1月1日

