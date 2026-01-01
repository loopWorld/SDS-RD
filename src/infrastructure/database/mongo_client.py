"""
SDS平台MongoDB异步客户端
使用Motor实现异步MongoDB连接
"""

from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from loguru import logger

from src.core.config import get_settings


class MongoDBClient:
    """MongoDB异步客户端单例类"""

    _instance: Optional["MongoDBClient"] = None
    _client: Optional[AsyncIOMotorClient] = None
    _database: Optional[AsyncIOMotorDatabase] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._client is None:
            self._initialize()

    def _initialize(self) -> None:
        """初始化MongoDB连接"""
        settings = get_settings()
        mongo_config = settings.mongodb

        # 构建连接URL
        connection_url = (
            f"mongodb://{mongo_config.username}:{mongo_config.password}@"
            f"{mongo_config.host}:{mongo_config.port}/{mongo_config.database}"
            f"?authSource={mongo_config.auth_source}"
        )

        # 创建客户端
        self._client = AsyncIOMotorClient(
            connection_url,
            minPoolSize=mongo_config.min_pool_size,
            maxPoolSize=mongo_config.max_pool_size,
            maxIdleTimeMS=mongo_config.max_idle_time_ms,
            connectTimeoutMS=mongo_config.connect_timeout_ms,
            serverSelectionTimeoutMS=mongo_config.server_selection_timeout_ms,
        )

        self._database = self._client[mongo_config.database]
        logger.info(f"MongoDB客户端初始化完成，连接到: {mongo_config.host}:{mongo_config.port}")

    @property
    def client(self) -> AsyncIOMotorClient:
        """获取MongoDB客户端"""
        if self._client is None:
            self._initialize()
        return self._client

    @property
    def database(self) -> AsyncIOMotorDatabase:
        """获取数据库实例"""
        if self._database is None:
            self._initialize()
        return self._database

    def get_collection(self, name: str) -> AsyncIOMotorCollection:
        """
        获取指定名称的集合

        Args:
            name: 集合名称

        Returns:
            AsyncIOMotorCollection实例
        """
        return self.database[name]

    async def close(self) -> None:
        """关闭MongoDB连接"""
        if self._client:
            self._client.close()
            self._client = None
            self._database = None
            logger.info("MongoDB连接已关闭")

    async def ping(self) -> bool:
        """
        测试MongoDB连接

        Returns:
            是否连接成功
        """
        try:
            # Motor异步客户端的正确连接测试方式
            # 使用database的command方法
            await self._client.admin.command('ping')
            return True
        except Exception as e:
            # 如果admin方式失败，尝试直接连接测试
            try:
                # 尝试访问数据库
                await self._database.command('ping')
                return True
            except Exception as e2:
                logger.error(f"MongoDB连接测试失败: {e}, {e2}")
                return False


# 全局客户端实例
_mongodb_client: Optional[MongoDBClient] = None


def get_mongo_client() -> MongoDBClient:
    """获取MongoDB客户端单例"""
    global _mongodb_client
    if _mongodb_client is None:
        _mongodb_client = MongoDBClient()
    return _mongodb_client


def get_database() -> AsyncIOMotorDatabase:
    """获取数据库实例（便捷函数）"""
    return get_mongo_client().database


def get_collection(collection_name: str) -> AsyncIOMotorCollection:
    """获取集合（便捷函数）"""
    return get_mongo_client().get_collection(collection_name)


# 集合名称辅助函数
def get_users_collection() -> AsyncIOMotorCollection:
    """获取用户集合"""
    return get_collection("users")


def get_roles_collection() -> AsyncIOMotorCollection:
    """获取角色集合"""
    return get_collection("roles")


def get_subaccounts_collection() -> AsyncIOMotorCollection:
    """获取子账号集合"""
    return get_collection("subaccounts")


def get_orders_collection() -> AsyncIOMotorCollection:
    """获取订单集合"""
    return get_collection("orders")


def get_factories_collection() -> AsyncIOMotorCollection:
    """获取工厂集合"""
    return get_collection("factories")


def get_platforms_collection() -> AsyncIOMotorCollection:
    """获取店铺集合"""
    return get_collection("platforms")


def get_templates_collection() -> AsyncIOMotorCollection:
    """获取模板集合"""
    return get_collection("templates")


def get_products_collection() -> AsyncIOMotorCollection:
    """获取产品集合"""
    return get_collection("products")


def get_audit_logs_collection() -> AsyncIOMotorCollection:
    """获取审计日志集合"""
    return get_collection("audit_logs")


async def init_collections() -> None:
    """初始化集合（如果不存在则创建）"""
    settings = get_settings()
    db = get_database()

    # 定义需要创建的集合
    collections = [
        "users", "roles", "subaccounts", "orders",
        "factories", "platforms", "templates", "products", "audit_logs"
    ]

    for collection_name in collections:
        # 检查集合是否存在
        collection_names = await db.list_collection_names()
        if collection_name not in collection_names:
            await db.create_collection(collection_name)
            logger.info(f"✅ 创建集合: {collection_name}")
        else:
            logger.debug(f"集合已存在: {collection_name}")

    logger.info("✅ 所有集合初始化完成")

