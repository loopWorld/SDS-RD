"""
SDS平台子账号隔离服务
基础设施层 - 端口隔离核心实现
"""

from typing import Optional
from src.domain.entities.user import User
from src.common.exceptions import (
    AuthenticationError,
    PortAccessDeniedError,
    SubaccountIsolationError
)
from src.core.port_config import PortAccessValidator


class SubaccountIsolation:
    """子账号端口隔离服务"""

    @staticmethod
    def validate_port_access(
        user: User,
        requested_port: str
    ) -> bool:
        """
        验证用户是否可以登录指定端口

        核心隔离逻辑：
        1. 子账号的port_type必须与请求端口完全匹配
        2. 主账号的port_access权限决定可访问端口

        Args:
            user: 用户对象
            requested_port: 请求的端口类型

        Returns:
            是否允许访问

        Raises:
            AuthenticationError: 用户不存在或已被禁用
            SubaccountIsolationError: 子账号端口隔离违规
        """
        if user is None:
            raise AuthenticationError("用户不存在")

        if not user.is_active:
            raise AuthenticationError("用户已被禁用")

        if user.is_deleted:
            raise AuthenticationError("用户已删除")

        # 端口隔离核心检查
        if user.user_type == "subaccount":
            return SubaccountIsolation._check_subaccount_port(user, requested_port)
        else:
            return SubaccountIsolation._check_main_account_port(user, requested_port)

    @staticmethod
    def _check_subaccount_port(
        user: User,
        requested_port: str
    ) -> bool:
        """
        检查子账号的端口访问权限

        规则：子账号的port_type必须与请求端口完全匹配
        """
        if user.port_type is None:
            raise AuthenticationError("子账号端口配置异常")

        if user.port_type != requested_port:
            raise SubaccountIsolationError(
                user_port=user.port_type,
                requested_port=requested_port
            )

        return True

    @staticmethod
    def _check_main_account_port(
        user: User,
        requested_port: str
    ) -> bool:
        """
        检查主账号的端口访问权限

        规则：根据PortAccessValidator检查权限
        """
        # 使用PortAccessValidator进行权限检查
        if not PortAccessValidator.validate_access(
            user_port_type="user",
            target_port=requested_port,
            is_subaccount=False
        ):
            raise PortAccessDeniedError(requested_port)

        return True

    @staticmethod
    def validate_port_access_for_data(
        user: User,
        data_port_type: str
    ) -> bool:
        """
        验证用户是否可以访问指定端口的数据

        用于数据隔离：
        - 子账号只能访问其所属端口的数据
        - 主账号可以访问授权端口的数据

        Args:
            user: 用户对象
            data_port_type: 数据所属端口类型

        Returns:
            是否可以访问
        """
        if user.user_type == "subaccount":
            # 子账号：严格端口匹配
            return user.port_type == data_port_type
        else:
            # 主账号：检查权限
            return PortAccessValidator.can_main_account_access(data_port_type)

    @staticmethod
    def get_accessible_ports(user: User) -> list:
        """
        获取用户可访问的端口列表

        Args:
            user: 用户对象

        Returns:
            可访问的端口列表
        """
        if user.user_type == "subaccount":
            return [user.port_type] if user.port_type else []
        else:
            return PortAccessValidator.get_allowed_ports("user", is_subaccount=False)

    @staticmethod
    def format_isolation_error(
        user_port_type: str,
        requested_port: str
    ) -> str:
        """
        格式化端口隔离错误消息

        Args:
            user_port_type: 用户端口类型
            requested_port: 请求端口

        Returns:
            错误消息
        """
        return f"该子账号属于{user_port_type}端口，无法访问{requested_port}端口"


class SubaccountIsolationMiddleware:
    """子账号隔离中间件辅助类"""

    @staticmethod
    def extract_port_from_path(path: str) -> Optional[str]:
        """从请求路径提取端口类型"""
        port_prefixes = ["/user/", "/factory/", "/admin/", "/dev/"]

        for prefix in port_prefixes:
            if path.startswith(prefix):
                return prefix.replace("/", "")

        return None

    @staticmethod
    def should_isolate(path: str) -> bool:
        """判断是否需要端口隔离"""
        port_type = SubaccountIsolationMiddleware.extract_port_from_path(path)
        return port_type is not None

    @staticmethod
    async def check_access(
        user: User,
        path: str
    ) -> bool:
        """
        检查用户对路径的访问权限

        Args:
            user: 用户对象
            path: 请求路径

        Returns:
            是否允许访问
        """
        port_type = SubaccountIsolationMiddleware.extract_port_from_path(path)

        if port_type is None:
            return True  # 不需要隔离

        return SubaccountIsolation.validate_port_access(user, port_type)

