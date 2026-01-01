"""
SDS平台认证API
接口层 - 认证相关API接口
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from src.application.use_cases.auth.login import (
    LoginUseCase,
    RegisterUseCase,
    TokenRefreshUseCase,
    LogoutUseCase
)
from src.application.dto.auth_dto import (
    LoginRequest,
    RegisterRequest,
    TokenRefreshRequest,
    LoginResponse,
    RegisterResponse,
    TokenRefreshResponse,
    ErrorResponse
)
from src.domain.entities.user import User
from src.interfaces.api.v1.dependencies import get_current_user, get_current_user_from_token


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post(
    "/login",
    response_model=LoginResponse,
    responses={
        401: {"model": ErrorResponse, "description": "认证失败"},
        403: {"model": ErrorResponse, "description": "端口访问被拒绝"}
    }
)
async def login(request: LoginRequest):
    """
    用户登录

    - 支持邮箱+密码登录
    - 验证端口访问权限（端口隔离）
    - 返回JWT Token
    """
    use_case = LoginUseCase()
    result = await use_case.execute(
        email=request.email,
        password=request.password,
        port_type=request.port_type
    )
    return LoginResponse(**result)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "参数错误"},
        409: {"model": ErrorResponse, "description": "用户已存在"}
    }
)
async def register(request: RegisterRequest):
    """
    用户注册

    - 创建新用户账号
    - 默认为主账号，可在授权端口登录
    """
    use_case = RegisterUseCase()
    user = await use_case.execute(
        username=request.username,
        email=request.email,
        password=request.password
    )
    return RegisterResponse(
        user_id=user.id,
        username=user.username,
        email=user.email
    )


@router.post(
    "/token/refresh",
    response_model=TokenRefreshResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Token无效或过期"}
    }
)
async def refresh_token(request: TokenRefreshRequest):
    """
    刷新Token

    - 使用刷新Token获取新的访问Token
    - 保持端口类型不变
    """
    use_case = TokenRefreshUseCase()
    result = await use_case.execute(
        refresh_token=request.refresh_token,
        port_type=request.port_type
    )
    return TokenRefreshResponse(
        access_token=result["access_token"],
        token_type=result["token_type"],
        expires_in=result["expires_in"]
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    用户登出

    - 当前实现为客户端清除Token
    """
    use_case = LogoutUseCase()
    await use_case.execute(user_id=current_user.id)
    return {"message": "登出成功"}


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    获取当前用户信息

    - 返回当前登录用户的详细信息
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "user_type": current_user.user_type,
        "port_type": current_user.port_type,
        "permissions": current_user.permissions,
        "is_active": current_user.is_active
    }

