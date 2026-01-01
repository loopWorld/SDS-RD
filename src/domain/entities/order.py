"""
SDS平台订单实体
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field

from src.core.constants import OrderStatus


class OrderItem(BaseModel):
    """订单项"""
    product_id: str = Field(..., description="产品ID")
    product_name: str = Field(..., description="产品名称")
    quantity: int = Field(..., ge=1, description="数量")
    unit_price: float = Field(..., ge=0, description="单价")
    total_price: float = Field(..., ge=0, description="总价")
    specifications: Dict[str, Any] = Field(default_factory=dict, description="规格参数")


class Order(BaseModel):
    """
    订单实体

    Attributes:
        id: 订单ID
        order_no: 订单号
        user_id: 用户ID
        factory_ids: 工厂ID列表
        platform: 平台名称
        platform_order_no: 平台订单号
        status: 订单状态
        items: 订单项列表
        total_amount: 总金额
        notes: 备注
        created_by_port: 创建端口
        created_at: 创建时间
        updated_at: 更新时间
    """
    id: Optional[str] = None
    order_no: str = Field(..., description="订单号")
    user_id: str = Field(..., description="用户ID")
    factory_ids: List[str] = Field(default_factory=list, description="工厂ID列表")
    platform: str = Field(..., description="平台名称")
    platform_order_no: Optional[str] = Field(None, description="平台订单号")
    status: OrderStatus = Field(default=OrderStatus.PENDING, description="订单状态")
    items: List[OrderItem] = Field(default_factory=list, description="订单项列表")
    total_amount: float = Field(default=0.0, ge=0, description="总金额")
    notes: Optional[str] = Field(None, description="备注")
    created_by_port: Literal["user", "admin"] = Field(
        default="user",
        description="创建端口"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def add_item(self, item: OrderItem) -> None:
        """添加订单项"""
        self.items.append(item)
        self._recalculate_total()

    def remove_item(self, product_id: str) -> bool:
        """移除订单项"""
        for i, item in enumerate(self.items):
            if item.product_id == product_id:
                self.items.pop(i)
                self._recalculate_total()
                return True
        return False

    def _recalculate_total(self) -> None:
        """重新计算总金额"""
        self.total_amount = sum(item.total_price for item in self.items)

    def update_status(self, status: OrderStatus) -> None:
        """更新订单状态"""
        self.status = status
        self.updated_at = datetime.utcnow()

    def is_pending(self) -> bool:
        """是否待处理"""
        return self.status == OrderStatus.PENDING

    def is_processing(self) -> bool:
        """是否处理中"""
        return self.status == OrderStatus.PROCESSING

    def is_completed(self) -> bool:
        """是否已完成"""
        return self.status == OrderStatus.COMPLETED

    def is_cancelled(self) -> bool:
        """是否已取消"""
        return self.status == OrderStatus.CANCELLED

    def can_be_cancelled(self) -> bool:
        """是否可以取消"""
        return self.status in [OrderStatus.PENDING, OrderStatus.PROCESSING]

    def assign_factory(self, factory_id: str) -> bool:
        """分配工厂"""
        if factory_id not in self.factory_ids:
            self.factory_ids.append(factory_id)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def unassign_factory(self, factory_id: str) -> bool:
        """取消工厂分配"""
        if factory_id in self.factory_ids:
            self.factory_ids.remove(factory_id)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def item_count(self) -> int:
        """获取订单项数量"""
        return sum(item.quantity for item in self.items)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }

