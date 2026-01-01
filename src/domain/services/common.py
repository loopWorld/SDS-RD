"""
SDS平台领域服务
封装核心业务逻辑
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from src.core.security import PasswordHandler


class PasswordHashService:
    """密码哈希服务"""

    @staticmethod
    def hash_password(password: str) -> str:
        """哈希密码"""
        return PasswordHandler.hash_password(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return PasswordHandler.verify_password(plain_password, hashed_password)

    @staticmethod
    def validate_password(
        password: str,
        min_length: int = 8,
        require_uppercase: bool = True,
        require_lowercase: bool = True,
        require_digit: bool = True,
        require_special: bool = False
    ) -> tuple[bool, str]:
        """验证密码强度"""
        return PasswordHandler.validate_password_strength(
            password,
            min_length,
            require_uppercase,
            require_lowercase,
            require_digit,
            require_special
        )


class PermissionCheckService:
    """权限检查服务"""

    # 权限层级
    PERMISSION_LEVELS = {
        "system": 100,
        "admin": 80,
        "port": 60,
        "resource": 40,
        "action": 20,
        "basic": 10
    }

    @classmethod
    def has_permission(
        cls,
        user_permissions: List[str],
        required_permission: str
    ) -> bool:
        """
        检查是否拥有指定权限

        Args:
            user_permissions: 用户权限列表
            required_permission: 所需权限

        Returns:
            是否拥有权限
        """
        # 检查通配符
        if "*" in user_permissions:
            return True

        # 检查管理权限
        if "admin:*" in user_permissions or "admin:" + required_permission in user_permissions:
            return True

        # 检查端口权限
        port = required_permission.split(":")[0]
        if f"{port}:*" in user_permissions:
            return True

        # 检查具体权限
        return required_permission in user_permissions

    @classmethod
    def has_any_permission(
        cls,
        user_permissions: List[str],
        required_permissions: List[str]
    ) -> bool:
        """
        检查是否拥有任一权限

        Args:
            user_permissions: 用户权限列表
            required_permissions: 所需权限列表

        Returns:
            是否拥有任一权限
        """
        return any(
            cls.has_permission(user_permissions, perm)
            for perm in required_permissions
        )

    @classmethod
    def has_all_permissions(
        cls,
        user_permissions: List[str],
        required_permissions: List[str]
    ) -> bool:
        """
        检查是否拥有所有权限

        Args:
            user_permissions: 用户权限列表
            required_permissions: 所需权限列表

        Returns:
            是否拥有所有权限
        """
        return all(
            cls.has_permission(user_permissions, perm)
            for perm in required_permissions
        )

    @classmethod
    def get_permission_level(cls, permission: str) -> int:
        """获取权限层级"""
        if permission.startswith("system:"):
            return cls.PERMISSION_LEVELS["system"]
        elif permission.startswith("admin:"):
            return cls.PERMISSION_LEVELS["admin"]
        elif permission.startswith("port:"):
            return cls.PERMISSION_LEVELS["port"]
        elif ":" in permission:
            parts = permission.split(":")
            if len(parts) == 2:
                return cls.PERMISSION_LEVELS["resource"]
        return cls.PERMISSION_LEVELS["basic"]

    @classmethod
    def get_highest_permission(
        cls,
        permissions: List[str]
    ) -> int:
        """获取最高权限层级"""
        if not permissions:
            return 0
        return max(cls.get_permission_level(p) for p in permissions)


class PortAccessService:
    """端口访问服务"""

    # 主账号默认端口
    DEFAULT_USER_PORTS = ["user", "factory"]

    # 管理员可访问端口
    ADMIN_PORTS = ["user", "factory", "admin"]

    # 开发者可访问端口
    DEV_PORTS = ["user", "factory", "admin", "dev"]

    @classmethod
    def can_main_account_access(cls, port_type: str) -> bool:
        """检查主账号是否可以访问指定端口"""
        return port_type in cls.DEFAULT_USER_PORTS

    @classmethod
    def can_admin_access(cls, port_type: str) -> bool:
        """检查管理员是否可以访问指定端口"""
        return port_type in cls.ADMIN_PORTS

    @classmethod
    def can_dev_access(cls, port_type: str) -> bool:
        """检查开发者是否可以访问指定端口"""
        return port_type in cls.DEV_PORTS

    @classmethod
    def get_allowed_ports(
        cls,
        user_port_type: str,
        is_subaccount: bool = False
    ) -> List[str]:
        """
        获取允许访问的端口列表

        Args:
            user_port_type: 用户当前的端口类型
            is_subaccount: 是否为子账号

        Returns:
            允许访问的端口列表
        """
        if is_subaccount:
            # 子账号只能访问其所属端口
            return [user_port_type] if user_port_type in cls.DEV_PORTS else []

        # 主账号根据端口类型确定权限
        if user_port_type == "admin":
            return cls.ADMIN_PORTS
        elif user_port_type == "dev":
            return cls.DEV_PORTS
        else:
            return cls.DEFAULT_USER_PORTS

    @classmethod
    def validate_access(
        cls,
        user_port_type: str,
        target_port: str,
        is_subaccount: bool = False
    ) -> bool:
        """
        验证用户是否可以访问目标端口

        Args:
            user_port_type: 用户当前的端口类型
            target_port: 目标端口
            is_subaccount: 是否为子账号

        Returns:
            是否允许访问
        """
        if is_subaccount:
            # 子账号：严格端口匹配
            return user_port_type == target_port

        # 主账号：根据权限配置检查
        allowed_ports = cls.get_allowed_ports(user_port_type, is_subaccount)
        return target_port in allowed_ports


class SubaccountService:
    """子账号服务（端口隔离核心）"""

    @staticmethod
    def validate_port_for_subaccount(port_type: str) -> bool:
        """验证端口类型是否有效"""
        return port_type in ["user", "factory", "admin", "dev"]

    @staticmethod
    def can_create_subaccount(port_type: str) -> bool:
        """检查是否可以在指定端口创建子账号"""
        return port_type in ["user", "factory", "admin", "dev"]

    @staticmethod
    def get_subaccount_port_type(parent_port_type: str = None) -> str:
        """
        根据父账号端口类型推断子账号端口类型

        Args:
            parent_port_type: 父账号端口类型

        Returns:
            子账号端口类型
        """
        if parent_port_type:
            return parent_port_type
        return "user"  # 默认用户端

    @classmethod
    def validate_port_access(
        cls,
        subaccount_port_type: str,
        requested_port: str
    ) -> bool:
        """
        验证子账号是否可以访问指定端口

        Args:
            subaccount_port_type: 子账号端口类型
            requested_port: 请求端口

        Returns:
            是否允许访问
        """
        return subaccount_port_type == requested_port

    @classmethod
    def filter_subaccounts_by_port(
        cls,
        subaccounts: List[Dict[str, Any]],
        port_type: str
    ) -> List[Dict[str, Any]]:
        """
        根据端口类型过滤子账号列表

        Args:
            subaccounts: 子账号列表
            port_type: 端口类型

        Returns:
            过滤后的子账号列表
        """
        return [
            sa for sa in subaccounts
            if sa.get("port_type") == port_type
        ]

    @classmethod
    def format_subaccount_error(
        cls,
        user_port: str,
        requested_port: str
    ) -> str:
        """
        格式化子账号访问错误消息

        Args:
            user_port: 用户端口类型
            requested_port: 请求端口

        Returns:
            错误消息
        """
        return f"该子账号属于{user_port}端口，无法登录{requested_port}端口"


class SubaccountFactoryService:
    """子账号工厂关联服务"""

    @classmethod
    def can_associate_factory(cls, port_type: str) -> bool:
        """检查是否可以关联工厂"""
        return port_type == "factory"

    @classmethod
    def validate_factory_access(
        cls,
        subaccount_port_type: str,
        subaccount_factories: List[str],
        factory_id: str
    ) -> bool:
        """
        验证子账号是否有权访问指定工厂

        Args:
            subaccount_port_type: 子账号端口类型
            subaccount_factories: 子账号分配的工厂列表
            factory_id: 工厂ID

        Returns:
            是否有权访问
        """
        # 只有工厂端子账号可以关联工厂
        if subaccount_port_type != "factory":
            return False

        # 检查工厂是否在分配列表中
        return factory_id in subaccount_factories

    @classmethod
    def filter_orders_by_factory_access(
        cls,
        orders: List[Dict[str, Any]],
        subaccount_port_type: str,
        subaccount_factories: List[str]
    ) -> List[Dict[str, Any]]:
        """
        根据子账号的工厂权限过滤订单

        Args:
            orders: 订单列表
            subaccount_port_type: 子账号端口类型
            subaccount_factories: 子账号分配的工厂列表

        Returns:
            过滤后的订单列表
        """
        if subaccount_port_type != "factory":
            return orders

        allowed_factory_ids = set(subaccount_factories)
        return [
            order for order in orders
            if set(order.get("factory_ids", [])) & allowed_factory_ids
        ]

    @classmethod
    def get_accessible_factories(
        cls,
        port_type: str,
        assigned_factories: List[str],
        all_factories: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        获取可访问的工厂列表

        Args:
            port_type: 端口类型
            assigned_factories: 分配的工厂ID列表
            all_factories: 所有工厂列表

        Returns:
            可访问的工厂列表
        """
        if port_type != "factory":
            return []

        return [
            f for f in all_factories
            if f.get("id") in assigned_factories
        ]

