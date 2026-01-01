"""
SDS平台权限实体
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Permission(BaseModel):
    """
    权限实体

    Attributes:
        id: 权限ID
        code: 权限代码
        name: 权限名称
        description: 权限描述
        category: 权限分类
        created_at: 创建时间
    """
    id: Optional[str] = None
    code: str = Field(..., description="权限代码")
    name: str = Field(..., description="权限名称")
    description: Optional[str] = Field(None, description="权限描述")
    category: str = Field(default="general", description="权限分类")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

