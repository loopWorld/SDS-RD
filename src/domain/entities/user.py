"""
SDS平台用户实体
领域层核心实体，封装用户业务逻辑
"""

from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, EmailStr, field_validator

from src.core.constants import PortTypeLiteral, UserType
from src.core.port_config import PortAccessValidator


class User(BaseModel):
    """
    用户实体（增强端口隔离支持）

    Attributes:
        id: 用户ID
        username: 用户名
        email: 邮箱
        phone: 手机号
        password_hash: 密码哈希
        wechat_openid: 微信OpenID
        wechat_unionid: 微信UnionID
        user_type: 用户类型（main/subaccount）
        port_type: 端口类型（端口隔离关键）
        parent_id: 主账号ID（子账号所属）
        role_ids: 角色ID列表
        permissions: 权限列表
        is_active: 是否激活
        is_deleted: 是否删除
        created_at: 创建时间
        updated_at: 更新时间
        last_login_at: 最后登录时间
        login_count: 登录次数
    """
    id: Optional[str] = None
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    phone: Optional[str] = Field(None, description="手机号")
    password_hash: str = Field(..., description="密码哈希")

    # 微信相关
    wechat_openid: Optional[str] = Field(None, description="微信OpenID")
    wechat_unionid: Optional[str] = Field(None, description="微信UnionID")

    # 用户类型和端口类型（端口隔离关键）
    user_type: Literal["main", "subaccount"] = Field(
        default="main",
        description="用户类型：main=主账号，subaccount=子账号"
    )
    port_type: Optional[PortTypeLiteral] = Field(
        default=None,
        description="端口类型：user/factory/admin/dev/null"
    )

    # 关联关系
    parent_id: Optional[str] = Field(None, description="主账号ID")
    role_ids: List[str] = Field(default_factory=list, description="角色ID列表")
    permissions: List[str] = Field(default_factory=list, description="权限列表")

    # 状态
    is_active: bool = Field(default=True, description="是否激活")
    is_deleted: bool = Field(default=False, description="是否删除")

    # 时间戳
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="创建时间"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="更新时间"
    )
    last_login_at: Optional[datetime] = Field(None, description="最后登录时间")
    login_count: int = Field(default=0, description="登录次数")

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """验证用户名格式"""
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("用户名只能包含字母、数字、下划线和连字符")
        return v.lower()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """验证手机号格式"""
        if v is None:
            return v
        if not v.isdigit() or len(v) != 11:
            raise ValueError("手机号格式不正确")
        return v

    def can_login_to_port(self, port_type: str) -> bool:
        """
        检查用户是否可以登录指定端口

        端口隔离规则：
        - 主账号（user_type=main）：port_type=None，可在授权端口登录
        - 子账号（user_type=subaccount）：port_type有值，仅能在对应端口登录

        Args:
            port_type: 目标端口类型

        Returns:
            是否可以登录
        """
        if self.user_type == "subaccount":
            # 子账号：严格端口匹配
            return self.port_type == port_type

        # 主账号：检查端口访问权限
        return PortAccessValidator.validate_access(
            user_port_type="user",  # 主账号默认端口
            target_port=port_type,
            is_subaccount=False
        )

    def can_access_port(self, port_type: str) -> bool:
        """
        检查用户是否可以访问指定端口（不仅仅是登录）

        Args:
            port_type: 端口类型

        Returns:
            是否可以访问
        """
        if self.user_type == "main":
            # 主账号：检查权限配置
            return PortAccessValidator.can_main_account_access(port_type)
        else:
            # 子账号：严格端口匹配
            return self.port_type == port_type

    def is_port_admin(self, port_type: str) -> bool:
        """检查是否是指定端口的管理员"""
        return "admin" in self.permissions or "admin:" + port_type in self.permissions

    def has_permission(self, permission: str) -> bool:
        """
        检查是否拥有指定权限

        Args:
            permission: 权限标识

        Returns:
            是否拥有权限
        """
        # 检查直接权限
        if permission in self.permissions:
            return True

        # 检查通配符权限
        if "*" in self.permissions or "admin:*" in self.permissions:
            return True

        # 检查端口权限
        port = self.port_type or "admin"
        if f"{port}:*" in self.permissions:
            return True

        return False

    def is_main_account(self) -> bool:
        """是否是主账号"""
        return self.user_type == "main"

    def is_subaccount(self) -> bool:
        """是否是子账号"""
        return self.user_type == "subaccount"

    def get_parent_user_id(self) -> Optional[str]:
        """获取父用户ID（子账号返回主账号ID，主账号返回None）"""
        return self.parent_id if self.is_subaccount() else None

    def to_minimal_dict(self) -> dict:
        """转换为最小字典（不包含敏感信息）"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "user_type": self.user_type,
            "port_type": self.port_type,
            "permissions": self.permissions,
            "is_active": self.is_active
        }

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

