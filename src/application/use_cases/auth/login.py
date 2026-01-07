"""
SDS平台认证用例
应用层 - 登录用例实现
"""

from typing import Optional, Dict, Any
from src.domain.entities.user import User
from src.domain.repositories.user_repository import UserRepository
from src.infrastructure.database.repositories.user_repository_impl import UserRepositoryImpl
from src.infrastructure.auth.port_token_manager import PortTokenManager
from src.infrastructure.auth.subaccount_isolation import SubaccountIsolation
from src.common.exceptions import AuthenticationError, ValidationError
from src.core.security import PasswordHandler


class LoginUseCase:
    """登录用例"""

    def __init__(
        self,
        user_repository: UserRepository = None,
        token_manager: PortTokenManager = None
    ):
        self.user_repository = user_repository or UserRepositoryImpl()
        self.token_manager = token_manager or PortTokenManager()

    async def execute(
        self,
        email: str,
        password: str,
        port_type: str
    ) -> Dict[str, Any]:
        """
        执行登录

        Args:
            email: 邮箱
            password: 密码
            port_type: 端口类型

        Returns:
            登录结果（包含Token信息）

        Raises:
            AuthenticationError: 认证失败
        """
        # 1. 查找用户
        user = await self.user_repository.get_by_email(email)
        if not user:
            raise AuthenticationError("用户不存在")

        # 2. 验证密码
        if not PasswordHandler.verify_password(password, user.password_hash):
            raise AuthenticationError("密码错误")

        # 3. 验证用户状态
        if not user.is_active:
            raise AuthenticationError("用户已被禁用")

        if user.is_deleted:
            raise AuthenticationError("用户已被删除")

        # 4. 端口隔离验证（关键）
        if not SubaccountIsolation.validate_port_access(user, port_type):
            raise AuthenticationError("无法访问此端口")

        # 5. 更新登录信息
        await self.user_repository.update_login_info(user.id)

        # 6. 创建Token
        token_response = self.token_manager.create_port_token(
            user_id=user.id,
            port_type=port_type,
            user_type=user.user_type,
            parent_user_id=user.parent_id,
            permissions=user.permissions
        )

        return {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "user_type": user.user_type,
            "port_type": user.port_type,
            "token": token_response
        }


class RegisterUseCase:
    """注册用例"""

    def __init__(
        self,
        user_repository: UserRepository = None
    ):
        self.user_repository = user_repository or UserRepositoryImpl()

    async def execute(
        self,
        username: str,
        email: str,
        password: str,
        port_type: str = "user"
    ) -> User:
        """
        执行注册

        Args:
            username: 用户名
            email: 邮箱
            password: 密码
            port_type: 端口类型

        Returns:
            创建的用户

        Raises:
            ValidationError: 参数验证失败
            DuplicateError: 用户已存在
        """
        # 1. 验证密码强度
        is_valid, error_msg = PasswordHandler.validate_password_strength(password)
        if not is_valid:
            raise ValidationError(error_msg)

        # 2. 创建用户
        password_hash = PasswordHandler.hash_password(password)

        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            user_type="main",
            port_type=None,  # 主账号port_type为None
            is_active=True
        )

        # 3. 保存用户
        return await self.user_repository.create(user)


class TokenRefreshUseCase:
    """Token刷新用例"""

    def __init__(
        self,
        user_repository: UserRepository = None,
        token_manager: PortTokenManager = None
    ):
        self.user_repository = user_repository or UserRepositoryImpl()
        self.token_manager = token_manager or PortTokenManager()

    async def execute(
        self,
        refresh_token: str,
        port_type: str
    ) -> Dict[str, Any]:
        """
        执行Token刷新

        Args:
            refresh_token: 刷新Token
            port_type: 端口类型

        Returns:
            新的Token信息

        Raises:
            AuthenticationError: Token无效或过期
        """
        # 1. 验证刷新Token
        try:
            new_token = self.token_manager.refresh_port_token(refresh_token, port_type)
            return new_token
        except Exception as e:
            raise AuthenticationError(f"Token刷新失败: {str(e)}")


class LogoutUseCase:
    """登出用例"""

    def __init__(self):
        pass

    async def execute(self, user_id: str) -> bool:
        """
        执行登出

        当前实现为客户端清除Token
        服务器端可以在这里实现Token黑名单等功能

        Args:
            user_id: 用户ID

        Returns:
            是否成功
        """
        # 更新最后活跃时间等
        return True


class PortAccessUseCase:
    """端口访问控制用例"""

    def __init__(self):
        pass

    def get_accessible_ports(self, user: User) -> list:
        """
        获取用户可访问的端口列表

        Args:
            user: 用户对象

        Returns:
            可访问的端口列表
        """
        return SubaccountIsolation.get_accessible_ports(user)

    def validate_port_access(
        self,
        user: User,
        port_type: str
    ) -> bool:
        """
        验证用户是否可以访问指定端口

        Args:
            user: 用户对象
            port_type: 端口类型

        Returns:
            是否可以访问
        """
        return SubaccountIsolation.validate_port_access(user, port_type)

