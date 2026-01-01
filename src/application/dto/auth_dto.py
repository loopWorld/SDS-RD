"""
SDS平台认证DTO
应用层 - 认证相关数据传输对象
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr


# ==================== 请求DTO ====================

class LoginRequest(BaseModel):
    """登录请求"""
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=6, description="密码")
    port_type: str = Field(..., description="端口类型: user/factory/admin/dev")


class RegisterRequest(BaseModel):
    """注册请求"""
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=8, description="密码")
    confirm_password: str = Field(..., description="确认密码")

    @classmethod
    def validate_password_match(cls, data):
        """验证密码是否匹配"""
        if data.password != data.confirm_password:
            raise ValueError("两次输入的密码不一致")
        return data


class TokenRefreshRequest(BaseModel):
    """Token刷新请求"""
    refresh_token: str = Field(..., description="刷新Token")
    port_type: str = Field(..., description="端口类型")


class LogoutRequest(BaseModel):
    """登出请求"""
    pass


# ==================== 响应DTO ====================

class TokenResponse(BaseModel):
    """Token响应"""
    access_token: str = Field(..., description="访问Token")
    refresh_token: Optional[str] = Field(None, description="刷新Token")
    token_type: str = Field(default="Bearer", description="Token类型")
    expires_in: int = Field(..., description="过期时间（秒）")
    port_type: str = Field(..., description="端口类型")


class LoginResponse(BaseModel):
    """登录响应"""
    user_id: str = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    user_type: str = Field(..., description="用户类型: main/subaccount")
    port_type: Optional[str] = Field(None, description="端口类型")
    token: TokenResponse = Field(..., description="Token信息")


class RegisterResponse(BaseModel):
    """注册响应"""
    user_id: str = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    message: str = Field(default="注册成功", description="消息")


class TokenRefreshResponse(BaseModel):
    """Token刷新响应"""
    access_token: str = Field(..., description="新的访问Token")
    token_type: str = Field(default="Bearer", description="Token类型")
    expires_in: int = Field(..., description="过期时间（秒）")


class LogoutResponse(BaseModel):
    """登出响应"""
    message: str = Field(default="登出成功", description="消息")


class ErrorResponse(BaseModel):
    """错误响应"""
    code: int = Field(..., description="错误码")
    message: str = Field(..., description="错误消息")
    details: Optional[Dict[str, Any]] = Field(None, description="详细信息")

