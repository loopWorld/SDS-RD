"""
SDS平台数据库初始化
创建必要的索引
"""

from loguru import logger
from src.infrastructure.database.mongo_client import (
    get_users_collection,
    get_roles_collection,
    get_subaccounts_collection,
    get_orders_collection,
    get_factories_collection,
    get_platforms_collection,
    get_templates_collection,
    get_products_collection,
    get_audit_logs_collection
)


async def init_indexes() -> None:
    """
    初始化数据库索引

    根据文档中的索引设计创建必要的索引
    """
    logger.info("开始初始化数据库索引...")

    # users集合索引
    users_collection = get_users_collection()
    await _create_users_indexes(users_collection)

    # roles集合索引
    roles_collection = get_roles_collection()
    await _create_roles_indexes(roles_collection)

    # subaccounts集合索引
    subaccounts_collection = get_subaccounts_collection()
    await _create_subaccounts_indexes(subaccounts_collection)

    # orders集合索引
    orders_collection = get_orders_collection()
    await _create_orders_indexes(orders_collection)

    # factories集合索引
    factories_collection = get_factories_collection()
    await _create_factories_indexes(factories_collection)

    # platforms集合索引
    platforms_collection = get_platforms_collection()
    await _create_platforms_indexes(platforms_collection)

    # templates集合索引
    templates_collection = get_templates_collection()
    await _create_templates_indexes(templates_collection)

    # products集合索引
    products_collection = get_products_collection()
    await _create_products_indexes(products_collection)

    # audit_logs集合索引
    audit_logs_collection = get_audit_logs_collection()
    await _create_audit_logs_indexes(audit_logs_collection)

    logger.info("数据库索引初始化完成")


async def _create_users_indexes(collection) -> None:
    """创建users集合索引"""
    # 简单索引
    await collection.create_index("email", unique=True)
    await collection.create_index("username", unique=True)
    await collection.create_index("phone")
    await collection.create_index("wechat_openid")
    await collection.create_index("parent_id")
    await collection.create_index("port_type")
    await collection.create_index("user_type")
    await collection.create_index("is_active")
    await collection.create_index("is_deleted")
    await collection.create_index("created_at")

    # 复合索引（端口隔离）
    await collection.create_index([("username", 1), ("port_type", 1)])
    await collection.create_index([("parent_id", 1), ("port_type", 1)])

    logger.debug("✅ users集合索引创建完成")


async def _create_roles_indexes(collection) -> None:
    """创建roles集合索引"""
    # 简单索引
    await collection.create_index("name")
    await collection.create_index("port_type")
    await collection.create_index("is_system")
    await collection.create_index("created_at")

    # 复合唯一索引
    await collection.create_index([("code", 1), ("port_type", 1)], unique=True)

    logger.debug("✅ roles集合索引创建完成")


async def _create_subaccounts_indexes(collection) -> None:
    """创建subaccounts集合索引"""
    # 简单索引
    await collection.create_index("email")
    await collection.create_index("parent_id")
    await collection.create_index("port_type")
    await collection.create_index("assigned_factories")
    await collection.create_index("is_active")
    await collection.create_index("created_at")

    # 复合索引（端口隔离）
    await collection.create_index([("parent_id", 1), ("port_type", 1)])
    await collection.create_index([("parent_id", 1), ("username", 1)])

    logger.debug("✅ subaccounts集合索引创建完成")


async def _create_orders_indexes(collection) -> None:
    """创建orders集合索引"""
    # 简单索引
    await collection.create_index("user_id")
    await collection.create_index("factory_ids")
    await collection.create_index("status")
    await collection.create_index("platform")
    await collection.create_index("created_by_port")
    await collection.create_index("created_at")

    # 唯一索引和复合索引
    await collection.create_index("order_no", unique=True)
    await collection.create_index([("user_id", 1), ("status", 1)])
    await collection.create_index([("factory_ids", 1), ("status", 1)])

    logger.debug("✅ orders集合索引创建完成")


async def _create_factories_indexes(collection) -> None:
    """创建factories集合索引"""
    # 简单索引
    await collection.create_index("owner_user_id")
    await collection.create_index("assigned_subaccount_ids")
    await collection.create_index("status")
    await collection.create_index("created_at")

    # 唯一索引
    await collection.create_index("code", unique=True)

    logger.debug("✅ factories集合索引创建完成")


async def _create_platforms_indexes(collection) -> None:
    """创建platforms集合索引"""
    # 简单索引
    await collection.create_index("user_id")
    await collection.create_index("platform_type")
    await collection.create_index("shop_id")
    await collection.create_index("is_active")
    await collection.create_index("bound_at")

    # 复合索引
    await collection.create_index([("user_id", 1), ("platform_type", 1)])

    logger.debug("✅ platforms集合索引创建完成")


async def _create_templates_indexes(collection) -> None:
    """创建templates集合索引"""
    # 简单索引
    await collection.create_index("name")
    await collection.create_index("type")
    await collection.create_index("is_system")
    await collection.create_index("created_by")
    await collection.create_index("created_at")

    logger.debug("✅ templates集合索引创建完成")


async def _create_products_indexes(collection) -> None:
    """创建products集合索引"""
    # 简单索引
    await collection.create_index("created_by")
    await collection.create_index("template_id")
    await collection.create_index("created_at")

    # 文本索引
    await collection.create_index([("name", "text")])

    logger.debug("✅ products集合索引创建完成")


async def _create_audit_logs_indexes(collection) -> None:
    """创建audit_logs集合索引"""
    # 简单索引
    await collection.create_index("user_id")
    await collection.create_index("user_port_type")
    await collection.create_index("action")
    await collection.create_index("resource_type")
    await collection.create_index("resource_id")
    await collection.create_index("created_at")

    # 复合索引（审计查询）
    await collection.create_index([("user_id", 1), ("user_port_type", 1)])
    await collection.create_index([("action", 1), ("created_at", -1)])

    logger.debug("✅ audit_logs集合索引创建完成")
