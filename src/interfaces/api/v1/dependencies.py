"""
SDS平台依赖注入
接口层 - FastAPI依赖配置
"""

from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.domain.entities.user import User
from src.infrastructure.database.repositories.user_repository_impl import UserRepositoryImpl
from src.infrastructure.auth.subaccount_isolation import SubaccountIsolation
from src.core.security import JWTTokenHandler
from src.common.exceptions import AuthenticationError


# HTTP Bearer Token安全方案
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme)
) -> User:
    """
    获取当前登录用户

    从Authorization头中提取Token并验证
    返回当前登录的用户对象

    Raises:
        AuthenticationError: Token无效或过期
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="缺少认证凭据",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        token = credentials.credentials
        handler = JWTTokenHandler()
        payload = handler.verify_token(token)

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Token无效")

        # 从数据库获取用户
        repo = UserRepositoryImpl()
        user = await repo.get_by_id(user_id)

        if not user:
            raise AuthenticationError("用户不存在")

        if not user.is_active:
            raise AuthenticationError("用户已被禁用")

        if user.is_deleted:
            raise AuthenticationError("用户已被删除")

        return user

    except Exception as e:
        if isinstance(e, AuthenticationError):
            raise
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


async def get_current_user_from_token(token: str) -> User:
    """
    从Token字符串获取当前用户

    用于不需要自动Bearer认证的场景
    """
    try:
        handler = JWTTokenHandler()
        payload = handler.verify_token(token)

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Token无效")

        repo = UserRepositoryImpl()
        user = await repo.get_by_id(user_id)

        if not user:
            raise AuthenticationError("用户不存在")

        return user

    except Exception as e:
        if isinstance(e, AuthenticationError):
            raise
        raise AuthenticationError("Token验证失败")


async def get_current_port_type(request: Request) -> Optional[str]:
    """
    从请求路径获取当前端口类型

    端口隔离：用于验证用户是否有权访问当前端口
    """
    path = request.url.path

    if path.startswith("/api/v1/user"):
        return "user"
    elif path.startswith("/api/v1/factory"):
        return "factory"
    elif path.startswith("/api/v1/admin"):
        return "admin"
    elif path.startswith("/api/v1/dev"):
        return "dev"

    return None


async def verify_port_access(
    request: Request,
    current_user: User = Depends(get_current_user)
) -> User:
    """
    验证用户对当前端口的访问权限

    端口隔离核心中间件
    """
    port_type = await get_current_port_type(request)

    if port_type is None:
        return current_user

    # 验证端口访问权限
    try:
        SubaccountIsolation.validate_port_access(current_user, port_type)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )

    return current_user


async def require_permission(permission: str):
    """
    创建依赖工厂，验证用户是否拥有指定权限

    Usage:
        @router.get("/resource", dependencies=[Depends(require_permission("resource:read"))])
    """
    async def permission_dependency(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if permission not in current_user.permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"缺少必要权限: {permission}"
            )
        return current_user

    return permission_dependency


async def require_subaccount_port(port_type: str):
    """
    创建依赖工厂，验证用户是否是指定端口的子账号

    Usage:
        @router.get("/factory-only", dependencies=[Depends(require_subaccount_port("factory"))])
    """
    async def port_dependency(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.user_type != "subaccount":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="此接口仅限子账号访问"
            )

        if current_user.port_type != port_type:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"此接口仅限{port_type}端口子账号访问"
            )

        return current_user

    return port_dependency


async def require_main_account():
    """
    创建依赖工厂，验证用户是否是主账号

    Usage:
        @router.post("/create-subaccount", dependencies=[Depends(require_main_account())])
    """
    async def main_account_dependency(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.user_type != "main":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="此接口仅限主账号使用"
            )
        return current_user

    return main_account_dependency


# 常用的权限依赖工厂
RequireUserRead = require_permission("user:read")
RequireUserCreate = require_permission("user:create")
RequireOrderRead = require_permission("order:read")
RequireOrderCreate = require_permission("order:create")
RequireFactoryRead = require_permission("factory:read")
RequireFactoryCreate = require_permission("factory:create")

