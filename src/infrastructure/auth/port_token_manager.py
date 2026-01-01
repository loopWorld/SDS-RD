"""
SDS平台端口Token管理器
基础设施层 - 多端口Token管理
"""

from typing import Dict, Optional
from datetime import datetime, timedelta
from src.core.security import JWTTokenHandler, TokenPayload
from src.core.config import get_settings


class PortTokenManager:
    """端口Token管理器"""

    def __init__(self):
        self._handler = None

    @property
    def handler(self) -> JWTTokenHandler:
        """获取JWT Token处理器"""
        if self._handler is None:
            self._handler = JWTTokenHandler()
        return self._handler

    def create_port_token(
        self,
        user_id: str,
        port_type: str,
        user_type: str = "main",
        parent_user_id: Optional[str] = None,
        roles: Optional[list] = None,
        permissions: Optional[list] = None
    ) -> Dict[str, str]:
        """
        创建指定端口的Token

        Args:
            user_id: 用户ID
            port_type: 端口类型
            user_type: 用户类型
            parent_user_id: 父用户ID（子账号）
            roles: 角色列表
            permissions: 权限列表

        Returns:
            Token信息字典
        """
        settings = get_settings()
        expiry_hours = settings.jwt.port_token_expiry.get(port_type, 24)

        access_token = self.handler.create_access_token(
            user_id=user_id,
            port_type=port_type,
            user_type=user_type,
            additional_claims={
                "parent_user_id": parent_user_id,
                "role_codes": roles or [],
                "permissions": permissions or []
            }
        )

        refresh_token = self.handler.create_refresh_token(
            user_id=user_id,
            port_type=port_type,
            user_type=user_type
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "expires_in": expiry_hours * 3600,
            "port_type": port_type
        }

    def verify_port_token(
        self,
        token: str,
        expected_port: str
    ) -> TokenPayload:
        """
        验证指定端口的Token

        Args:
            token: JWT Token
            expected_port: 期望的端口类型

        Returns:
            Token载荷

        Raises:
            JWTError: Token验证失败
        """
        payload = self.handler.verify_token(token)

        # 检查端口类型是否匹配
        token_port = payload.get("port_type")
        if token_port and token_port != expected_port:
            from jose import JWTError
            raise JWTError(f"Token端口不匹配: 期望{expected_port}, 实际{token_port}")

        return TokenPayload.from_jwt_payload(payload)

    def get_token_expiry(self, token: str) -> Optional[datetime]:
        """获取Token过期时间"""
        return self.handler.get_token_expiry(token)

    def is_token_expired(self, token: str) -> bool:
        """检查Token是否已过期"""
        return self.handler.is_token_expired(token)


class MultiPortTokenManager:
    """多端口Token管理器"""

    def __init__(self):
        self._manager = PortTokenManager()

    def create_tokens_for_user(
        self,
        user_id: str,
        user_type: str = "main",
        parent_user_id: Optional[str] = None,
        roles: Optional[list] = None,
        permissions: Optional[list] = None,
        accessible_ports: Optional[list] = None
    ) -> Dict[str, Dict[str, str]]:
        """
        为用户创建所有可访问端口的Token

        Args:
            user_id: 用户ID
            user_type: 用户类型
            parent_user_id: 父用户ID（子账号）
            roles: 角色列表
            permissions: 权限列表
            accessible_ports: 可访问端口列表（默认根据用户类型确定）

        Returns:
            各端口的Token信息
        """
        from src.infrastructure.auth.subaccount_isolation import SubaccountIsolation

        # 确定可访问端口
        if accessible_ports is None:
            # 使用隔离服务获取可访问端口
            from src.domain.entities.user import User
            # 创建临时用户对象用于获取可访问端口
            temp_user = User(
                id=user_id,
                username="",
                email="",
                password_hash="",
                user_type=user_type,
                permissions=permissions or []
            )
            accessible_ports = SubaccountIsolation.get_accessible_ports(temp_user)

        # 为每个端口创建Token
        tokens = {}
        for port_type in accessible_ports:
            tokens[port_type] = self._manager.create_port_token(
                user_id=user_id,
                port_type=port_type,
                user_type=user_type,
                parent_user_id=parent_user_id,
                roles=roles,
                permissions=permissions
            )

        return tokens

    def refresh_port_token(
        self,
        refresh_token: str,
        port_type: str
    ) -> Dict[str, str]:
        """
        刷新指定端口的Token

        Args:
            refresh_token: 刷新Token
            port_type: 端口类型

        Returns:
            新的Token信息
        """
        # 验证刷新Token
        payload = self._manager.handler.verify_token(refresh_token)

        # 验证端口类型
        token_port = payload.get("port_type")
        if token_port and token_port != port_type:
            from jose import JWTError
            raise JWTError(f"刷新Token端口不匹配")

        # 创建新的Access Token
        user_id = payload.get("sub")
        user_type = payload.get("user_type", "main")

        return self._manager.create_port_token(
            user_id=user_id,
            port_type=port_type,
            user_type=user_type
        )

