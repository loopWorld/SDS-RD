"""
SDS平台工厂仓储实现
基础设施层 - MongoDB数据库操作
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId

from src.domain.entities.factory import Factory
from src.domain.repositories.factory_repository import FactoryRepository
from src.infrastructure.database.mongo_client import get_factories_collection
from src.common.exceptions import NotFoundError, DuplicateError
from src.core.constants import FactoryStatus


class FactoryRepositoryImpl(FactoryRepository):
    """工厂仓储实现"""

    def __init__(self):
        self._collection = None

    @property
    def collection(self):
        """获取工厂集合"""
        if self._collection is None:
            self._collection = get_factories_collection()
        return self._collection

    def _factory_to_dict(self, factory: Factory) -> Dict[str, Any]:
        """将Factory对象转换为字典"""
        data = factory.model_dump()
        if factory.id:
            data["_id"] = ObjectId(factory.id)
        return data

    def _dict_to_factory(self, data: Dict[str, Any]) -> Factory:
        """将字典转换为Factory对象"""
        if data.get("_id"):
            data["id"] = str(data["_id"])
            del data["_id"]

        # 转换status
        if isinstance(data.get("status"), str):
            data["status"] = FactoryStatus(data["status"])

        return Factory(**data)

    async def create(self, factory: Factory) -> Factory:
        """创建工厂"""
        # 检查工厂代码是否已存在
        existing = await self.get_by_code(factory.code)
        if existing:
            raise DuplicateError("工厂", "code", factory.code)

        data = self._factory_to_dict(factory)
        data.pop("_id", None)

        result = await self.collection.insert_one(data)
        factory.id = str(result.inserted_id)
        return factory

    async def get_by_id(self, factory_id: str) -> Optional[Factory]:
        """根据ID获取工厂"""
        try:
            object_id = ObjectId(factory_id)
        except Exception:
            return None

        data = await self.collection.find_one({"_id": object_id})
        return self._dict_to_factory(data) if data else None

    async def get_by_code(self, code: str) -> Optional[Factory]:
        """根据代码获取工厂"""
        data = await self.collection.find_one({"code": code.upper()})
        return self._dict_to_factory(data) if data else None

    async def update(self, factory: Factory) -> Factory:
        """更新工厂"""
        if not factory.id:
            raise ValueError("工厂ID不能为空")

        data = self._factory_to_dict(factory)
        data.pop("_id", None)
        data["updated_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(factory.id)},
            {"$set": data}
        )

        if result.matched_count == 0:
            raise NotFoundError("工厂", factory.id)

        return factory

    async def delete(self, factory_id: str) -> bool:
        """删除工厂"""
        result = await self.collection.delete_one({"_id": ObjectId(factory_id)})
        return result.deleted_count > 0

    async def list(
        self,
        owner_user_id: str = None,
        status: FactoryStatus = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取工厂列表"""
        query = {}

        if owner_user_id:
            query["owner_user_id"] = owner_user_id

        if status:
            query["status"] = status.value

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        factories = []
        async for data in cursor:
            factories.append(self._dict_to_factory(data))

        return factories

    async def count(
        self,
        owner_user_id: str = None,
        status: FactoryStatus = None
    ) -> int:
        """统计工厂数量"""
        query = {}

        if owner_user_id:
            query["owner_user_id"] = owner_user_id

        if status:
            query["status"] = status.value

        return await self.collection.count_documents(query)

    async def get_by_owner(
        self,
        owner_user_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取指定用户的所有工厂"""
        return await self.list(owner_user_id=owner_user_id, page=page, page_size=page_size)

    async def get_by_subaccount(
        self,
        subaccount_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取分配给子账号的工厂列表"""
        query = {
            "assigned_subaccount_ids": subaccount_id
        }

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        factories = []
        async for data in cursor:
            factories.append(self._dict_to_factory(data))

        return factories

    async def assign_subaccount(
        self,
        factory_id: str,
        subaccount_id: str
    ) -> bool:
        """分配子账号"""
        result = await self.collection.update_one(
            {"_id": ObjectId(factory_id)},
            {
                "$addToSet": {"assigned_subaccount_ids": subaccount_id},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0

    async def revoke_subaccount(
        self,
        factory_id: str,
        subaccount_id: str
    ) -> bool:
        """撤销子账号分配"""
        result = await self.collection.update_one(
            {"_id": ObjectId(factory_id)},
            {
                "$pull": {"assigned_subaccount_ids": subaccount_id},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0

    async def update_status(
        self,
        factory_id: str,
        status: FactoryStatus
    ) -> bool:
        """更新工厂状态"""
        result = await self.collection.update_one(
            {"_id": ObjectId(factory_id)},
            {
                "$set": {
                    "status": status.value,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def get_active_factories(
        self,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取活跃工厂列表"""
        return await self.list(status=FactoryStatus.ACTIVE, page=page, page_size=page_size)

