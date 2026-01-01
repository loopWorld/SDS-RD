"""
SDS平台子账号仓储实现
基础设施层 - MongoDB数据库操作
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId

from src.domain.entities.subaccount import Subaccount
from src.domain.repositories.subaccount_repository import SubaccountRepository
from src.infrastructure.database.mongo_client import get_subaccounts_collection
from src.common.exceptions import NotFoundError, DuplicateError


class SubaccountRepositoryImpl(SubaccountRepository):
    """子账号仓储实现"""

    def __init__(self):
        self._collection = None

    @property
    def collection(self):
        """获取子账号集合"""
        if self._collection is None:
            self._collection = get_subaccounts_collection()
        return self._collection

    def _subaccount_to_dict(self, subaccount: Subaccount) -> Dict[str, Any]:
        """将Subaccount对象转换为字典"""
        data = subaccount.model_dump()
        if subaccount.id:
            data["_id"] = ObjectId(subaccount.id)
        return data

    def _dict_to_subaccount(self, data: Dict[str, Any]) -> Subaccount:
        """将字典转换为Subaccount对象"""
        if data.get("_id"):
            data["id"] = str(data["_id"])
            del data["_id"]

        return Subaccount(**data)

    async def create(self, subaccount: Subaccount) -> Subaccount:
        """创建子账号"""
        # 检查邮箱是否已存在
        existing = await self.get_by_email(subaccount.email)
        if existing:
            raise DuplicateError("子账号", "email", subaccount.email)

        # 检查用户名+父账号是否已存在
        existing = await self.get_by_username_and_parent(
            subaccount.username,
            subaccount.parent_id
        )
        if existing:
            raise DuplicateError("子账号", "username", subaccount.username)

        data = self._subaccount_to_dict(subaccount)
        data.pop("_id", None)

        result = await self.collection.insert_one(data)
        subaccount.id = str(result.inserted_id)
        return subaccount

    async def get_by_id(self, subaccount_id: str) -> Optional[Subaccount]:
        """根据ID获取子账号"""
        try:
            object_id = ObjectId(subaccount_id)
        except Exception:
            return None

        data = await self.collection.find_one({"_id": object_id})
        return self._dict_to_subaccount(data) if data else None

    async def get_by_email(self, email: str) -> Optional[Subaccount]:
        """根据邮箱获取子账号"""
        data = await self.collection.find_one({"email": email.lower()})
        return self._dict_to_subaccount(data) if data else None

    async def get_by_username_and_parent(
        self,
        username: str,
        parent_id: str
    ) -> Optional[Subaccount]:
        """根据用户名和父账号获取子账号"""
        data = await self.collection.find_one({
            "username": username.lower(),
            "parent_id": parent_id
        })
        return self._dict_to_subaccount(data) if data else None

    async def update(self, subaccount: Subaccount) -> Subaccount:
        """更新子账号"""
        if not subaccount.id:
            raise ValueError("子账号ID不能为空")

        data = self._subaccount_to_dict(subaccount)
        data.pop("_id", None)
        data["updated_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(subaccount.id)},
            {"$set": data}
        )

        if result.matched_count == 0:
            raise NotFoundError("子账号", subaccount.id)

        return subaccount

    async def delete(self, subaccount_id: str) -> bool:
        """删除子账号"""
        result = await self.collection.delete_one({"_id": ObjectId(subaccount_id)})
        return result.deleted_count > 0

    async def list(
        self,
        parent_id: str,
        port_type: str = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[Subaccount]:
        """获取子账号列表"""
        query = {"parent_id": parent_id}

        if port_type:
            query["port_type"] = port_type

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        subaccounts = []
        async for data in cursor:
            subaccounts.append(self._dict_to_subaccount(data))

        return subaccounts

    async def count(
        self,
        parent_id: str,
        port_type: str = None
    ) -> int:
        """统计子账号数量"""
        query = {"parent_id": parent_id}

        if port_type:
            query["port_type"] = port_type

        return await self.collection.count_documents(query)

    async def get_by_port_type(
        self,
        parent_id: str,
        port_type: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Subaccount]:
        """根据端口类型获取子账号"""
        return await self.list(parent_id=parent_id, port_type=port_type, page=page, page_size=page_size)

    async def count_by_port(
        self,
        parent_id: str,
        port_type: str
    ) -> int:
        """统计指定端口的子账号数量"""
        return await self.count(parent_id=parent_id, port_type=port_type)

    async def assign_factory(
        self,
        subaccount_id: str,
        factory_id: str
    ) -> bool:
        """分配工厂给子账号"""
        result = await self.collection.update_one(
            {"_id": ObjectId(subaccount_id)},
            {
                "$addToSet": {"assigned_factories": factory_id},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0

    async def revoke_factory(
        self,
        subaccount_id: str,
        factory_id: str
    ) -> bool:
        """撤销子账号的工厂分配"""
        result = await self.collection.update_one(
            {"_id": ObjectId(subaccount_id)},
            {
                "$pull": {"assigned_factories": factory_id},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0

    async def get_factories(
        self,
        subaccount_id: str
    ) -> List[str]:
        """获取子账号分配的工厂列表"""
        subaccount = await self.get_by_id(subaccount_id)
        if subaccount:
            return subaccount.assigned_factories
        return []

    async def deactivate(self, subaccount_id: str) -> bool:
        """停用子账号"""
        result = await self.collection.update_one(
            {"_id": ObjectId(subaccount_id)},
            {
                "$set": {
                    "is_active": False,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def activate(self, subaccount_id: str) -> bool:
        """激活子账号"""
        result = await self.collection.update_one(
            {"_id": ObjectId(subaccount_id)},
            {
                "$set": {
                    "is_active": True,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

