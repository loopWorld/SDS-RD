"""
SDS平台用户仓储实现
基础设施层 - MongoDB数据库操作
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId

from src.domain.entities.user import User
from src.domain.repositories.user_repository import UserRepository
from src.infrastructure.database.mongo_client import get_users_collection
from src.common.exceptions import NotFoundError, DuplicateError


class UserRepositoryImpl(UserRepository):
    """用户仓储实现"""

    def __init__(self):
        self._collection = None

    @property
    def collection(self):
        """获取用户集合"""
        if self._collection is None:
            self._collection = get_users_collection()
        return self._collection

    def _user_to_dict(self, user: User) -> Dict[str, Any]:
        """将User对象转换为字典"""
        data = user.model_dump()
        if user.id:
            data["_id"] = ObjectId(user.id)
        return data

    def _dict_to_user(self, data: Dict[str, Any]) -> User:
        """将字典转换为User对象"""
        if data.get("_id"):
            data["id"] = str(data["_id"])
            del data["_id"]
        return User(**data)

    async def create(self, user: User) -> User:
        """创建用户"""
        # 检查邮箱是否已存在
        existing = await self.get_by_email(user.email)
        if existing:
            raise DuplicateError("用户", "email", user.email)

        # 检查用户名是否已存在
        existing = await self.get_by_username(user.username)
        if existing:
            raise DuplicateError("用户", "username", user.username)

        data = self._user_to_dict(user)
        data.pop("_id", None)  # 确保MongoDB生成新的_id

        result = await self.collection.insert_one(data)
        user.id = str(result.inserted_id)
        return user

    async def get_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        try:
            object_id = ObjectId(user_id)
        except Exception:
            return None

        data = await self.collection.find_one({
            "_id": object_id,
            "is_deleted": False
        })
        return self._dict_to_user(data) if data else None

    async def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        data = await self.collection.find_one({
            "email": email.lower(),
            "is_deleted": False
        })
        return self._dict_to_user(data) if data else None

    async def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        data = await self.collection.find_one({
            "username": username.lower(),
            "is_deleted": False
        })
        return self._dict_to_user(data) if data else None

    async def get_by_wechat_openid(self, openid: str) -> Optional[User]:
        """根据微信OpenID获取用户"""
        data = await self.collection.find_one({
            "wechat_openid": openid,
            "is_deleted": False
        })
        return self._dict_to_user(data) if data else None

    async def update(self, user: User) -> User:
        """更新用户"""
        if not user.id:
            raise ValueError("用户ID不能为空")

        data = self._user_to_dict(user)
        data.pop("_id", None)
        data["updated_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(user.id)},
            {"$set": data}
        )

        if result.matched_count == 0:
            raise NotFoundError("用户", user.id)

        return user

    async def delete(self, user_id: str) -> bool:
        """删除用户（软删除）"""
        result = await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_deleted": True,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: dict = None
    ) -> List[User]:
        """获取用户列表"""
        query = {"is_deleted": False}

        if filters:
            if filters.get("user_type"):
                query["user_type"] = filters["user_type"]
            if filters.get("port_type"):
                query["port_type"] = filters["port_type"]
            if filters.get("is_active") is not None:
                query["is_active"] = filters["is_active"]

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        users = []
        async for data in cursor:
            users.append(self._dict_to_user(data))

        return users

    async def count(self, filters: dict = None) -> int:
        """统计用户数量"""
        query = {"is_deleted": False}

        if filters:
            if filters.get("user_type"):
                query["user_type"] = filters["user_type"]
            if filters.get("port_type"):
                query["port_type"] = filters["port_type"]
            if filters.get("is_active") is not None:
                query["is_active"] = filters["is_active"]

        return await self.collection.count_documents(query)

    async def get_subaccounts(
        self,
        parent_id: str,
        port_type: str = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[User]:
        """获取主账号的子账号列表"""
        query = {
            "parent_id": parent_id,
            "user_type": "subaccount",
            "is_deleted": False
        }

        if port_type:
            query["port_type"] = port_type

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        users = []
        async for data in cursor:
            users.append(self._dict_to_user(data))

        return users

    async def count_subaccounts_by_port(
        self,
        parent_id: str,
        port_type: str
    ) -> int:
        """统计主账号在指定端口的子账号数量"""
        return await self.collection.count_documents({
            "parent_id": parent_id,
            "user_type": "subaccount",
            "port_type": port_type,
            "is_deleted": False
        })

    async def get_by_port_type(
        self,
        port_type: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[User]:
        """根据端口类型获取用户列表"""
        query = {
            "port_type": port_type,
            "user_type": "subaccount",
            "is_deleted": False
        }

        skip = (page - 1) * page_size
        cursor = self.collection.find(query).skip(skip).limit(page_size).sort("created_at", -1)

        users = []
        async for data in cursor:
            users.append(self._dict_to_user(data))

        return users

    async def deactivate(self, user_id: str) -> bool:
        """停用用户"""
        result = await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_active": False,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def activate(self, user_id: str) -> bool:
        """激活用户"""
        result = await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_active": True,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def update_login_info(self, user_id: str) -> bool:
        """更新登录信息"""
        result = await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "last_login_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                "$inc": {"login_count": 1}
            }
        )
        return result.modified_count > 0

