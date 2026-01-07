"""
SDS平台子账号用例
应用层 - 创建和管理子账号用例
"""

from typing import Literal, Dict, Any
from src.domain.entities.user import User
from src.domain.entities.subaccount import Subaccount
from src.domain.repositories.user_repository import UserRepository
from src.domain.repositories.subaccount_repository import SubaccountRepository
from src.infrastructure.database.repositories.user_repository_impl import UserRepositoryImpl
from src.infrastructure.database.repositories.subaccount_repository_impl import SubaccountRepositoryImpl
from src.common.exceptions import (
    AuthenticationError,
    SubaccountCreationError,
    SubaccountLimitExceededError,
    AuthorizationError
)
from src.core.security import PasswordHandler
from src.core.config import get_settings


PortType = Literal["user", "factory", "admin", "dev"]


class CreateSubaccountUseCase:
    """创建子账号用例（端口隔离版）"""

    def __init__(
        self,
        user_repository: UserRepository = None,
        subaccount_repository: SubaccountRepository = None
    ):
        self.user_repository = user_repository or UserRepositoryImpl()
        self.subaccount_repository = subaccount_repository or SubaccountRepositoryImpl()

    async def execute(
        self,
        parent_user: User,
        username: str,
        email: str,
        password: str,
        port_type: PortType,
        permissions: list = None,
        assigned_factories: list = None
    ) -> Subaccount:
        """
        创建子账号

        Args:
            parent_user: 主账号
            username: 子账号用户名
            email: 子账号邮箱
            password: 密码
            port_type: 端口类型（强制指定）
            permissions: 权限列表
            assigned_factories: 分配的工厂列表

        Returns:
            创建的子账号

        Raises:
            SubaccountCreationError: 创建失败
            SubaccountLimitExceededError: 子账号数量超限
        """
        # 1. 验证端口是否允许创建子账号
        if not self._can_create_subaccount_for_port(port_type):
            raise SubaccountCreationError(f"{port_type}端口不允许创建子账号")

        # 2. 验证密码强度
        is_valid, error_msg = PasswordHandler.validate_password_strength(password)
        if not is_valid:
            raise SubaccountCreationError(error_msg)

        # 3. 检查子账号数量限制
        await self._check_subaccount_limit(parent_user.id, port_type)

        # 4. 检查是否是工厂端子账号且分配了工厂
        if port_type == "factory" and assigned_factories:
            # 验证工厂是否存在
            from src.infrastructure.database.repositories.factory_repository_impl import (
                FactoryRepositoryImpl
            )
            factory_repo = FactoryRepositoryImpl()
            for factory_id in assigned_factories:
                factory = await factory_repo.get_by_id(factory_id)
                if not factory:
                    raise SubaccountCreationError(f"工厂不存在: {factory_id}")
                if factory.owner_user_id != parent_user.id:
                    raise SubaccountCreationError(f"无权分配工厂: {factory_id}")

        # 5. 验证权限
        if permissions is None:
            settings = get_settings()
            permissions = settings.subaccount.default_permissions

        # 6. 创建子账号实体
        subaccount = Subaccount(
            parent_id=parent_user.id,
            username=username,
            email=email,
            user_type="subaccount",
            port_type=port_type,  # 强制指定端口类型
            permissions=permissions,
            assigned_factories=assigned_factories or [],
            is_active=True
        )

        # 7. 哈希密码
        subaccount.password_hash = PasswordHandler.hash_password(password)

        # 8. 保存子账号
        created_subaccount = await self.subaccount_repository.create(subaccount)

        # 9. 同时在users集合中创建对应记录（用于统一认证）
        user = User(
            username=username,
            email=email,
            password_hash=subaccount.password_hash,
            user_type="subaccount",
            port_type=port_type,
            parent_id=parent_user.id,
            permissions=permissions,
            is_active=True
        )
        await self.user_repository.create(user)

        return created_subaccount

    def _can_create_subaccount_for_port(self, port_type: PortType) -> bool:
        """检查是否可以在指定端口创建子账号"""
        allowed_ports = ["user", "factory", "admin", "dev"]
        return port_type in allowed_ports

    async def _check_subaccount_limit(
        self,
        parent_id: str,
        port_type: PortType
    ) -> None:
        """检查子账号数量是否超限"""
        settings = get_settings()
        limits = settings.subaccount.limits

        max_count = limits.get(port_type, 0)
        if max_count == 0:
            raise SubaccountCreationError(f"{port_type}端口不允许创建子账号")

        current_count = await self.subaccount_repository.count_by_port(
            parent_id,
            port_type
        )

        if current_count >= max_count:
            raise SubaccountLimitExceededError(port_type, max_count)


class UpdateSubaccountUseCase:
    """更新子账号用例"""

    def __init__(
        self,
        user_repository: UserRepository = None,
        subaccount_repository: SubaccountRepository = None
    ):
        self.user_repository = user_repository or UserRepositoryImpl()
        self.subaccount_repository = subaccount_repository or SubaccountRepositoryImpl()

    async def execute(
        self,
        subaccount_id: str,
        parent_user_id: str,
        permissions: list = None,
        is_active: bool = None
    ) -> Subaccount:
        """
        更新子账号

        Args:
            subaccount_id: 子账号ID
            parent_user_id: 主账号ID（用于权限验证）
            permissions: 权限列表
            is_active: 是否激活

        Returns:
            更新后的子账号

        Raises:
            AuthorizationError: 无权操作
        """
        # 1. 获取子账号
        subaccount = await self.subaccount_repository.get_by_id(subaccount_id)
        if not subaccount:
            raise AuthenticationError("子账号不存在")

        # 2. 验证归属
        if subaccount.parent_id != parent_user_id:
            raise AuthorizationError("无权操作此子账号")

        # 3. 更新字段
        if permissions is not None:
            subaccount.permissions = permissions

        if is_active is not None:
            subaccount.is_active = is_active

        # 4. 保存更新
        updated_subaccount = await self.subaccount_repository.update(subaccount)

        # 5. 同时更新users集合中的记录
        user = await self.user_repository.get_by_id(subaccount_id)
        if user:
            user.permissions = subaccount.permissions
            user.is_active = subaccount.is_active
            await self.user_repository.update(user)

        return updated_subaccount


class DeleteSubaccountUseCase:
    """删除子账号用例"""

    def __init__(
        self,
        user_repository: UserRepository = None,
        subaccount_repository: SubaccountRepository = None
    ):
        self.user_repository = user_repository or UserRepositoryImpl()
        self.subaccount_repository = subaccount_repository or SubaccountRepositoryImpl()

    async def execute(
        self,
        subaccount_id: str,
        parent_user_id: str
    ) -> bool:
        """
        删除子账号

        Args:
            subaccount_id: 子账号ID
            parent_user_id: 主账号ID（用于权限验证）

        Returns:
            是否成功

        Raises:
            AuthorizationError: 无权操作
        """
        # 1. 获取子账号
        subaccount = await self.subaccount_repository.get_by_id(subaccount_id)
        if not subaccount:
            raise AuthenticationError("子账号不存在")

        # 2. 验证归属
        if subaccount.parent_id != parent_user_id:
            raise AuthorizationError("无权操作此子账号")

        # 3. 删除子账号
        success = await self.subaccount_repository.delete(subaccount_id)

        if success:
            # 4. 同时删除users集合中的记录
            await self.user_repository.delete(subaccount_id)

        return success


class ListSubaccountsUseCase:
    """列出子账号用例"""

    def __init__(
        self,
        subaccount_repository: SubaccountRepository = None
    ):
        self.subaccount_repository = subaccount_repository or SubaccountRepositoryImpl()

    async def execute(
        self,
        parent_user_id: str,
        port_type: PortType = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        列出子账号

        Args:
            parent_user_id: 主账号ID
            port_type: 端口类型（可选）
            page: 页码
            page_size: 每页数量

        Returns:
            子账号列表和总数
        """
        subaccounts = await self.subaccount_repository.list(
            parent_id=parent_user_id,
            port_type=port_type,
            page=page,
            page_size=page_size
        )

        total = await self.subaccount_repository.count(
            parent_id=parent_user_id,
            port_type=port_type
        )

        return {
            "subaccounts": subaccounts,
            "total": total,
            "page": page,
            "page_size": page_size
        }


class AssignFactoryToSubaccountUseCase:
    """分配工厂给子账号用例"""

    def __init__(
        self,
        subaccount_repository: SubaccountRepository = None,
        factory_repository = None
    ):
        self.subaccount_repository = subaccount_repository or SubaccountRepositoryImpl()

    async def execute(
        self,
        subaccount_id: str,
        parent_user_id: str,
        factory_id: str
    ) -> bool:
        """
        分配工厂给子账号

        Args:
            subaccount_id: 子账号ID
            parent_user_id: 主账号ID
            factory_id: 工厂ID

        Returns:
            是否成功

        Raises:
            AuthenticationError: 子账号不存在
            AuthorizationError: 无权操作
        """
        # 1. 获取子账号
        subaccount = await self.subaccount_repository.get_by_id(subaccount_id)
        if not subaccount:
            raise AuthenticationError("子账号不存在")

        # 2. 验证归属
        if subaccount.parent_id != parent_user_id:
            raise AuthorizationError("无权操作此子账号")

        # 3. 验证是否是工厂端子账号
        if subaccount.port_type != "factory":
            raise AuthorizationError("只有工厂端子账号可以分配工厂")

        # 4. 分配工厂
        return await self.subaccount_repository.assign_factory(subaccount_id, factory_id)


class RevokeFactoryFromSubaccountUseCase:
    """撤销子账号工厂分配用例"""

    def __init__(
        self,
        subaccount_repository: SubaccountRepository = None
    ):
        self.subaccount_repository = subaccount_repository or SubaccountRepositoryImpl()

    async def execute(
        self,
        subaccount_id: str,
        parent_user_id: str,
        factory_id: str
    ) -> bool:
        """
        撤销子账号的工厂分配

        Args:
            subaccount_id: 子账号ID
            parent_user_id: 主账号ID
            factory_id: 工厂ID

        Returns:
            是否成功
        """
        # 1. 获取子账号
        subaccount = await self.subaccount_repository.get_by_id(subaccount_id)
        if not subaccount:
            raise AuthenticationError("子账号不存在")

        # 2. 验证归属
        if subaccount.parent_id != parent_user_id:
            raise AuthorizationError("无权操作此子账号")

        # 3. 撤销工厂分配
        return await self.subaccount_repository.revoke_factory(subaccount_id, factory_id)

