"""
SDS平台订单仓储接口
领域层抽象接口定义
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.order import Order
from src.core.constants import OrderStatus


class OrderRepository(ABC):
    """订单仓储接口（抽象基类）"""

    @abstractmethod
    async def create(self, order: Order) -> Order:
        """创建订单"""
        pass

    @abstractmethod
    async def get_by_id(self, order_id: str) -> Optional[Order]:
        """根据ID获取订单"""
        pass

    @abstractmethod
    async def get_by_order_no(self, order_no: str) -> Optional[Order]:
        """根据订单号获取订单"""
        pass

    @abstractmethod
    async def update(self, order: Order) -> Order:
        """更新订单"""
        pass

    @abstractmethod
    async def delete(self, order_id: str) -> bool:
        """删除订单"""
        pass

    @abstractmethod
    async def list(
        self,
        user_id: str = None,
        factory_id: str = None,
        status: OrderStatus = None,
        page: int = 1,
        page_size: int = 20,
        created_by_port: str = None
    ) -> List[Order]:
        """获取订单列表"""
        pass

    @abstractmethod
    async def count(
        self,
        user_id: str = None,
        factory_id: str = None,
        status: OrderStatus = None,
        created_by_port: str = None
    ) -> int:
        """统计订单数量"""
        pass

    @abstractmethod
    async def get_by_user(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Order]:
        """获取用户的订单列表"""
        pass

    @abstractmethod
    async def get_by_factory(
        self,
        factory_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Order]:
        """获取分配给工厂的订单列表"""
        pass

    @abstractmethod
    async def update_status(
        self,
        order_id: str,
        status: OrderStatus
    ) -> bool:
        """更新订单状态"""
        pass

    @abstractmethod
    async def assign_factory(
        self,
        order_id: str,
        factory_id: str
    ) -> bool:
        """分配工厂"""
        pass

    @abstractmethod
    async def unassign_factory(
        self,
        order_id: str,
        factory_id: str
    ) -> bool:
        """取消工厂分配"""
        pass

    @abstractmethod
    async def filter_by_factories(
        self,
        orders: List[Order],
        allowed_factory_ids: list
    ) -> List[Order]:
        """根据工厂权限过滤订单"""
        pass

