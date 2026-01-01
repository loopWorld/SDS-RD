"""
SDS平台子账号实体
端口隔离关键实体
"""

from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, EmailStr

from src.core.constants import PortTypeLiteral


class Subaccount(BaseModel):
    """
    子账号实体（端口隔离关键）

    子账号与主账号关联，但只能在其归属的端口登录。

    Attributes:
        id: 子账号ID
        parent_id: 主账号ID
        username: 用户名
        email: 邮箱
        user_type: 用户类型（固定为subaccount）
        port_type: 端口类型（强制指定）
        assigned_factories: 分配的工厂列表（仅工厂端子账号使用）
        permissions: 权限列表
        is_active: 是否激活
        created_at: 创建时间
        updated_at: 更新时间
    """
    id: Optional[str] = None
    parent_id: str = Field(..., description="主账号ID")
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    user_type: Literal["subaccount"] = Field(
        default="subaccount",
        description="用户类型：固定为subaccount"
    )
    port_type: PortTypeLiteral = Field(
        ...,
        description="端口类型：user/factory/admin/dev"
    )
    assigned_factories: List[str] = Field(
        default_factory=list,
        description="分配的工厂ID列表（仅工厂端子账号使用）"
    )
    permissions: List[str] = Field(default_factory=list, description="权限列表")
    is_active: bool = Field(default=True, description="是否激活")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def can_login_to_port(self, port_type: str) -> bool:
        """
        检查子账号是否可以登录指定端口

        端口隔离规则：子账号只能在其归属端口登录
        """
        return self.port_type == port_type

    def is_factory_subaccount(self) -> bool:
        """是否是工厂端子账号"""
        return self.port_type == "factory"

    def assign_factory(self, factory_id: str) -> bool:
        """
        分配工厂给子账号

        Args:
            factory_id: 工厂ID

        Returns:
            是否分配成功
        """
        if factory_id not in self.assigned_factories:
            self.assigned_factories.append(factory_id)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def revoke_factory(self, factory_id: str) -> bool:
        """
        撤销子账号的工厂分配

        Args:
            factory_id: 工厂ID

        Returns:
            是否撤销成功
        """
        if factory_id in self.assigned_factories:
            self.assigned_factories.remove(factory_id)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def can_access_factory(self, factory_id: str) -> bool:
        """检查是否可以访问指定工厂"""
        if not self.is_factory_subaccount():
            return False
        return factory_id in self.assigned_factories

    def to_user_dict(self) -> dict:
        """转换为用户字典（用于统一处理）"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "user_type": self.user_type,
            "port_type": self.port_type,
            "parent_id": self.parent_id,
            "permissions": self.permissions,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

