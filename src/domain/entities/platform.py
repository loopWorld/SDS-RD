"""
SDS平台店铺实体
"""

from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class Platform(BaseModel):
    """
    店铺实体（平台绑定）

    Attributes:
        id: 店铺ID
        user_id: 所属用户ID
        platform_name: 平台名称
        platform_type: 平台类型
        shop_name: 店铺名称
        shop_id: 店铺ID
        api_credentials: API凭证
        is_active: 是否激活
        bound_at: 绑定时间
    """
    id: Optional[str] = None
    user_id: str = Field(..., description="所属用户ID")
    platform_name: str = Field(..., description="平台名称")
    platform_type: str = Field(..., description="平台类型")
    shop_name: str = Field(..., description="店铺名称")
    shop_id: str = Field(..., description="店铺ID")
    api_credentials: Dict[str, Any] = Field(
        default_factory=dict,
        description="API凭证"
    )
    is_active: bool = Field(default=True, description="是否激活")
    bound_at: datetime = Field(default_factory=datetime.utcnow)

    def deactivate(self) -> None:
        """停用店铺"""
        self.is_active = False

    def activate(self) -> None:
        """激活店铺"""
        self.is_active = True

    def update_credentials(self, credentials: Dict[str, Any]) -> None:
        """更新API凭证"""
        self.api_credentials.update(credentials)

    def has_credentials(self) -> bool:
        """是否有API凭证"""
        return len(self.api_credentials) > 0

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

