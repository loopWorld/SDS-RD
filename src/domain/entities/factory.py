"""
SDS平台工厂实体
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from src.core.constants import FactoryStatus


class Factory(BaseModel):
    """
    工厂实体

    Attributes:
        id: 工厂ID
        name: 工厂名称
        code: 工厂代码
        contact_person: 联系人
        contact_phone: 联系电话
        address: 地址
        owner_user_id: 所属用户ID
        assigned_subaccount_ids: 分配的子账号ID列表
        status: 工厂状态
        created_at: 创建时间
        updated_at: 更新时间
    """
    id: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=100, description="工厂名称")
    code: str = Field(..., description="工厂代码")
    contact_person: str = Field(..., description="联系人")
    contact_phone: Optional[str] = Field(None, description="联系电话")
    address: Optional[str] = Field(None, description="地址")
    owner_user_id: str = Field(..., description="所属用户ID")
    assigned_subaccount_ids: List[str] = Field(
        default_factory=list,
        description="分配的子账号ID列表"
    )
    status: FactoryStatus = Field(
        default=FactoryStatus.ACTIVE,
        description="工厂状态"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def assign_subaccount(self, subaccount_id: str) -> bool:
        """分配子账号"""
        if subaccount_id not in self.assigned_subaccount_ids:
            self.assigned_subaccount_ids.append(subaccount_id)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def revoke_subaccount(self, subaccount_id: str) -> bool:
        """撤销子账号分配"""
        if subaccount_id in self.assigned_subaccount_ids:
            self.assigned_subaccount_ids.remove(subaccount_id)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def is_active(self) -> bool:
        """是否活跃"""
        return self.status == FactoryStatus.ACTIVE

    def is_inactive(self) -> bool:
        """是否非活跃"""
        return self.status == FactoryStatus.INACTIVE

    def is_suspended(self) -> bool:
        """是否暂停"""
        return self.status == FactoryStatus.SUSPENDED

    def activate(self) -> None:
        """激活工厂"""
        self.status = FactoryStatus.ACTIVE
        self.updated_at = datetime.utcnow()

    def deactivate(self) -> None:
        """停用工厂"""
        self.status = FactoryStatus.INACTIVE
        self.updated_at = datetime.utcnow()

    def suspend(self) -> None:
        """暂停工厂"""
        self.status = FactoryStatus.SUSPENDED
        self.updated_at = datetime.utcnow()

    def can_be_assigned_to(self, subaccount_id: str) -> bool:
        """检查是否可以分配给指定子账号"""
        return subaccount_id not in self.assigned_subaccount_ids

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

