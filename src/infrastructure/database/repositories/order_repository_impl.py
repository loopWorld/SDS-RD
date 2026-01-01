"""
SDS平台订单仓储实现
基础设施层 - MongoDB数据库操作
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId

from src.domain.entities.order import Order, OrderItem
from src.domain.repositories.order_repository import OrderRepository
from src.infrastructure.database.mongo_client import get_orders_collection
from src.common.exceptions import NotFoundError
from src.core.constants import OrderStatus


class OrderRepositoryImpl(OrderRepository):
    """订单仓储实现"""

    def __init__(self):
        self._collection = None

    @property
    def collection(self):
        """获取订单集合"""
        if self._collection is None:
            self._collection = get_orders_collection()
        return self._collection

    def _order_to_dict(self, order: Order) -> Dict[str, Any]:
        """将Order对象转换为字典"""
        data = order.model_dump()
        if order.id:
            data["_id"] = ObjectId(order.id)

        # 转换OrderItem列表
        if order.items:
            data["items"] = [
                item.model_dump() for item in order.items
            ]

        return data

    def _dict_to_order(self, data: Dict[str, Any]) -> Order:
        """将字典转换为Order对象"""
        if data.get("_id"):
            data["id"] = str(data["_id"])
            del data["_id"]

        # 转换OrderItem列表
        if data.get("items"):
            data["items"] = [
                OrderItem(**item) for item in data["items"]
            ]

        # 转换status
        if isinstance(data.get("status"), str):
            data["status"] = OrderStatus(data["status"])

        return Order(**data)

    async def create(self, order: Order) -> Order:
        """创建订单"""
        # 检查订单号是否已存在
        existing = await self.get_by_order_no(order.order_no)
        if existing:
            raise ValueError(f"订单号已存在: {order.order_no}")

        data = self._order_to_dict(order)
        data.pop("_id", None)

        result = await self.collection.insert_one(data)
        order.id = str(result.inserted_id)
        return order

    async def get_by_id(self, order_id: str) -> Optional[Order]:
        """根据ID获取订单"""
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return None

        data = await self.collection.find_one({"_id": object_id})
        return self._dict_to_order(data) if data else None

    async def get_by_order_no(self, order_no: str) -> Optional[Order]:
        """根据订单号获取订单"""
        data = await self.collection.find_one({"order_no": order_no})
        return self._dict_to_order(data) if data else None

    async def update(self, order: Order) -> Order:
        """更新订单"""
        if not order.id:
            raise ValueError("订单ID不能为空")

        data = self._order_to_dict(order)
        data.pop("_id", None)
        data["updated_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(order.id)},
            {"$set": data}
        )

        if result.matched_count == 0:
            raise NotFoundError("订单", order.id)

        return order

    async def delete(self, order_id: str) -> bool:
        """删除订单"""
        result = await self.collection.delete_one({"_id": ObjectId(order_id)})
        return result.deleted_count > 0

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
        query = {}

        if user_id:
            query["user_id"] = user_id

        if factory_id:
            query["factory_ids"] = factory_id

        if status:
            query["status"] = status.value

        if created_by_port:
            query["created_by_port"] = created_by_port

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        orders = []
        async for data in cursor:
            orders.append(self._dict_to_order(data))

        return orders

    async def count(
        self,
        user_id: str = None,
        factory_id: str = None,
        status: OrderStatus = None,
        created_by_port: str = None
    ) -> int:
        """统计订单数量"""
        query = {}

        if user_id:
            query["user_id"] = user_id

        if factory_id:
            query["factory_ids"] = factory_id

        if status:
            query["status"] = status.value

        if created_by_port:
            query["created_by_port"] = created_by_port

        return await self.collection.count_documents(query)

    async def get_by_user(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Order]:
        """获取用户的订单列表"""
        return await self.list(user_id=user_id, page=page, page_size=page_size)

    async def get_by_factory(
        self,
        factory_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Order]:
        """获取分配给工厂的订单列表"""
        return await self.list(factory_id=factory_id, page=page, page_size=page_size)

    async def update_status(
        self,
        order_id: str,
        status: OrderStatus
    ) -> bool:
        """更新订单状态"""
        result = await self.collection.update_one(
            {"_id": ObjectId(order_id)},
            {
                "$set": {
                    "status": status.value,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def assign_factory(
        self,
        order_id: str,
        factory_id: str
    ) -> bool:
        """分配工厂"""
        result = await self.collection.update_one(
            {"_id": ObjectId(order_id)},
            {
                "$addToSet": {"factory_ids": factory_id},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0

    async def unassign_factory(
        self,
        order_id: str,
        factory_id: str
    ) -> bool:
        """取消工厂分配"""
        result = await self.collection.update_one(
            {"_id": ObjectId(order_id)},
            {
                "$pull": {"factory_ids": factory_id},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0

    async def filter_by_factories(
        self,
        orders: List[Order],
        allowed_factory_ids: list
    ) -> List[Order]:
        """根据工厂权限过滤订单"""
        allowed_ids = set(allowed_factory_ids)
        return [
            order for order in orders
            if set(order.factory_ids) & allowed_ids
        ]

