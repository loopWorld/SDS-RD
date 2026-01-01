"""
SDS平台角色实体
"""

from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field

from src.core.constants import PortTypeLiteral


class Role(BaseModel):
    """
    角色实体

    Attributes:
        id: 角色ID
        name: 角色名称
        code: 角色代码
        description: 角色描述
        port_type: 端口类型
        permissions: 权限列表
        is_system: 是否系统角色
        created_at: 创建时间
        updated_at: 更新时间
    """
    id: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=50, description="角色名称")
    code: str = Field(..., min_length=1, max_length=50, description="角色代码")
    description: Optional[str] = Field(None, description="角色描述")
    port_type: Optional[PortTypeLiteral] = Field(
        default=None,
        description="端口类型：user/factory/admin/dev/null"
    )
    permissions: List[str] = Field(default_factory=list, description="权限列表")
    is_system: bool = Field(default=False, description="是否系统角色")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def has_permission(self, permission: str) -> bool:
        """检查是否拥有指定权限"""
        return permission in self.permissions

    def add_permission(self, permission: str) -> None:
        """添加权限"""
        if permission not in self.permissions:
            self.permissions.append(permission)
            self.updated_at = datetime.utcnow()

    def remove_permission(self, permission: str) -> None:
        """移除权限"""
        if permission in self.permissions:
            self.permissions.remove(permission)
            self.updated_at = datetime.utcnow()

    def is_port_specific(self) -> bool:
        """是否指定了端口类型"""
        return self.port_type is not None

    def matches_port(self, port_type: str) -> bool:
        """检查是否匹配指定端口"""
        if self.port_type is None:
            return True  # 通用角色
        return self.port_type == port_type

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

