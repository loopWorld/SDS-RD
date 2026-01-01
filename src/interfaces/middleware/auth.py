"""
SDS平台认证中间件
接口层 - 认证和端口访问控制中间件
"""

from typing import Callable
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

from src.infrastructure.auth.subaccount_isolation import SubaccountIsolation
from src.infrastructure.database.repositories.user_repository_impl import UserRepositoryImpl
from src.core.security import JWTTokenHandler


class AuthenticationMiddleware(BaseHTTPMiddleware):
    """认证中间件"""

    # 排除的路径（不需要认证）
    EXCLUDE_PATHS = [
        "/docs",
        "/redoc",
        "/openapi.json",
        "/health",
        "/api/v1/auth/login",
        "/api/v1/auth/register",
    ]

    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable):
        # 检查是否需要认证
        if self._should_skip_auth(request):
            return await call_next(request)

        # 获取Token
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return await call_next(request)

        token = auth_header.split(" ")[1]

        try:
            # 验证Token
            handler = JWTTokenHandler()
            payload = handler.verify_token(token)

            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="无效的Token"
                )

            # 获取用户信息
            repo = UserRepositoryImpl()
            user = await repo.get_by_id(user_id)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户不存在"
                )

            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户已被禁用"
                )

            # 将用户信息添加到请求状态
            request.state.user = user
            request.state.user_payload = payload

        except HTTPException:
            raise
        except Exception as e:
            return await call_next(request)

        return await call_next(request)

    def _should_skip_auth(self, request: Request) -> bool:
        """检查是否应该跳过认证"""
        path = request.url.path

        for exclude_path in self.EXCLUDE_PATHS:
            if path.startswith(exclude_path):
                return True

        return False


class PortAccessMiddleware(BaseHTTPMiddleware):
    """端口访问控制中间件

    实现子账号端口隔离
    """

    # 端口前缀映射
    PORT_PREFIXES = {
        "/api/v1/user": "user",
        "/api/v1/factory": "factory",
        "/api/v1/admin": "admin",
        "/api/v1/dev": "dev",
    }

    # 不需要端口隔离的路径
    EXCLUDE_PATHS = [
        "/api/v1/auth/",  # 认证相关
        "/docs",
        "/redoc",
        "/openapi.json",
        "/health",
    ]

    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable):
        # 检查是否需要端口隔离
        port_type = self._get_port_type(request.url.path)

        if port_type is None:
            return await call_next(request)

        # 检查是否排除
        if self._should_skip(request.url.path):
            return await call_next(request)

        # 检查是否有用户信息
        user = getattr(request.state, "user", None)
        if user is None:
            return await call_next(request)

        try:
            # 验证端口访问权限
            SubaccountIsolation.validate_port_access(user, port_type)

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=str(e)
            )

        return await call_next(request)

    def _get_port_type(self, path: str) -> str:
        """从路径获取端口类型"""
        for prefix, port_type in self.PORT_PREFIXES.items():
            if path.startswith(prefix):
                return port_type
        return None

    def _should_skip(self, path: str) -> bool:
        """检查是否应该跳过端口检查"""
        for exclude_path in self.EXCLUDE_PATHS:
            if path.startswith(exclude_path):
                return True
        return False


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""

    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable):
        import time
        from loguru import logger

        start_time = time.time()

        # 记录请求
        logger.info(
            f"→ {request.method} {request.url.path} "
            f"from {request.client.host if request.client else 'unknown'}"
        )

        # 处理请求
        response = await call_next(request)

        # 计算耗时
        process_time = time.time() - start_time

        # 记录响应
        logger.info(
            f"← {request.method} {request.url.path} "
            f"[{response.status_code}] ({process_time:.3f}s)"
        )

        # 添加处理时间到响应头
        response.headers["X-Process-Time"] = str(process_time)

        return response


class ExceptionHandlingMiddleware(BaseHTTPMiddleware):
    """异常处理中间件"""

    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable):
        try:
            return await call_next(request)

        except Exception as e:
            from fastapi.responses import JSONResponse

            # 记录异常
            from loguru import logger
            logger.exception(f"请求处理异常: {e}")

            # 返回统一错误响应
            return JSONResponse(
                status_code=getattr(e, "status_code", 500),
                content={
                    "code": getattr(e, "code", "ERROR"),
                    "message": str(e),
                    "details": getattr(e, "details", None)
                }
            )

