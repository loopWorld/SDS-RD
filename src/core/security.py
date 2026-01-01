"""
SDS平台安全模块
包含密码加密、Token生成和验证等安全相关功能
"""

import bcrypt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
from jose import jwt as jose_jwt, JWTError

from src.core.config import get_settings, JWTConfig
from src.core.constants import (
    TOKEN_TYPE_ACCESS,
    TOKEN_TYPE_REFRESH,
)


class PasswordHandler:
    """密码处理类"""

    def __init__(self, config: Optional[JWTConfig] = None):
        self.config = config or get_settings().jwt

    @staticmethod
    def hash_password(password: str) -> str:
        """
        使用bcrypt加密密码

        Args:
            password: 原始密码

        Returns:
            加密后的密码哈希
        """
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        验证密码是否匹配

        Args:
            plain_password: 原始密码
            hashed_password: 加密后的密码

        Returns:
            是否匹配
        """
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )

    @staticmethod
    def validate_password_strength(
        password: str,
        min_length: int = 8,
        require_uppercase: bool = True,
        require_lowercase: bool = True,
        require_digit: bool = True,
        require_special: bool = False
    ) -> tuple[bool, str]:
        """
        验证密码强度

        Args:
            password: 密码
            min_length: 最小长度
            require_uppercase: 是否需要大写字母
            require_lowercase: 是否需要小写字母
            require_digit: 是否需要数字
            require_special: 是否需要特殊字符

        Returns:
            (是否通过, 错误信息)
        """
        errors = []

        if len(password) < min_length:
            errors.append(f"密码长度至少{min_length}位")

        if require_uppercase and not any(c.isupper() for c in password):
            errors.append("密码必须包含大写字母")

        if require_lowercase and not any(c.islower() for c in password):
            errors.append("密码必须包含小写字母")

        if require_digit and not any(c.isdigit() for c in password):
            errors.append("密码必须包含数字")

        if require_special and not any(c in "!@#$%^&*()_+-=[]{}|;':\",./<>?" for c in password):
            errors.append("密码必须包含特殊字符")

        if errors:
            return False, "; ".join(errors)

        return True, ""


class JWTTokenHandler:
    """JWT Token处理类"""

    def __init__(self, config: Optional[JWTConfig] = None):
        self.config = config or get_settings().jwt
        self.secret_key = self.config.secret_key
        self.algorithm = self.config.algorithm
        self.access_token_expire_minutes = self.config.access_token_expire_minutes
        self.refresh_token_expire_days = self.config.refresh_token_expire_days

    def create_access_token(
        self,
        user_id: str,
        port_type: str,
        user_type: str = "main",
        additional_claims: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        创建访问Token

        Args:
            user_id: 用户ID
            port_type: 端口类型
            user_type: 用户类型（main/subaccount）
            additional_claims: 额外的声明

        Returns:
            JWT Token字符串
        """
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)

        payload = {
            "sub": user_id,
            "type": TOKEN_TYPE_ACCESS,
            "port_type": port_type,
            "user_type": user_type,
            "exp": expire,
            "iat": datetime.utcnow(),
        }

        if additional_claims:
            payload.update(additional_claims)

        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def create_refresh_token(
        self,
        user_id: str,
        port_type: str,
        user_type: str = "main"
    ) -> str:
        """
        创建刷新Token

        Args:
            user_id: 用户ID
            port_type: 端口类型
            user_type: 用户类型

        Returns:
            JWT Refresh Token字符串
        """
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)

        payload = {
            "sub": user_id,
            "type": TOKEN_TYPE_REFRESH,
            "port_type": port_type,
            "user_type": user_type,
            "exp": expire,
            "iat": datetime.utcnow(),
        }

        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        验证Token并返回载荷

        Args:
            token: JWT Token字符串

        Returns:
            Token载荷字典

        Raises:
            JWTError: Token验证失败
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return payload
        except JWTError as e:
            raise JWTError(f"Token验证失败: {str(e)}")

    def get_token_expiry(self, token: str) -> Optional[datetime]:
        """
        获取Token过期时间

        Args:
            token: JWT Token字符串

        Returns:
            过期时间的datetime对象，如果无法解析则返回None
        """
        try:
            payload = self.verify_token(token)
            exp = payload.get("exp")
            if exp:
                return datetime.fromtimestamp(exp)
            return None
        except JWTError:
            return None

    def is_token_expired(self, token: str) -> bool:
        """
        检查Token是否已过期

        Args:
            token: JWT Token字符串

        Returns:
            是否已过期
        """
        try:
            payload = self.verify_token(token)
            exp = payload.get("exp")
            if exp:
                return datetime.utcnow().timestamp() > exp
            return False
        except JWTError:
            return True


class TokenPayload:
    """Token载荷数据类"""

    def __init__(
        self,
        user_id: str,
        port_type: str,
        token_type: str,
        user_type: str = "main",
        parent_user_id: Optional[str] = None,
        roles: Optional[list[str]] = None,
        permissions: Optional[list[str]] = None,
        exp: Optional[int] = None,
        iat: Optional[int] = None
    ):
        self.user_id = user_id
        self.port_type = port_type
        self.token_type = token_type
        self.user_type = user_type
        self.parent_user_id = parent_user_id
        self.roles = roles or []
        self.permissions = permissions or []
        self.exp = exp
        self.iat = iat

    @classmethod
    def from_jwt_payload(cls, payload: Dict[str, Any]) -> "TokenPayload":
        """
        从JWT载荷创建TokenPayload对象

        Args:
            payload: JWT载荷字典

        Returns:
            TokenPayload实例
        """
        return cls(
            user_id=payload.get("sub", ""),
            port_type=payload.get("port_type", ""),
            token_type=payload.get("type", ""),
            user_type=payload.get("user_type", "main"),
            parent_user_id=payload.get("parent_user_id"),
            roles=payload.get("role_codes", []),
            permissions=payload.get("permissions", []),
            exp=payload.get("exp"),
            iat=payload.get("iat")
        )


def create_token_response(
    access_token: str,
    refresh_token: Optional[str] = None,
    token_type: str = "Bearer",
    expires_in: int = 86400
) -> Dict[str, Any]:
    """
    创建标准的Token响应格式

    Args:
        access_token: 访问Token
        refresh_token: 刷新Token（可选）
        token_type: Token类型
        expires_in: 过期时间（秒）

    Returns:
        响应字典
    """
    response = {
        "access_token": access_token,
        "token_type": token_type,
        "expires_in": expires_in,
    }

    if refresh_token:
        response["refresh_token"] = refresh_token

    return response

