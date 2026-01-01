"""
SDS平台值对象
封装值对象的验证和业务逻辑
"""

from dataclasses import dataclass
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, field_validator
import re


class Email(BaseModel):
    """
    邮箱值对象

    提供邮箱格式验证和域名检查功能
    """
    value: EmailStr

    @field_validator("value")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        """验证邮箱格式"""
        # 基本的格式验证由EmailStr完成
        # 这里可以添加额外的验证逻辑
        return v.lower()

    def get_domain(self) -> str:
        """获取邮箱域名"""
        return self.value.split("@")[1]

    def is_corporate_email(self, corporate_domains: list = None) -> bool:
        """
        检查是否是企业邮箱

        Args:
            corporate_domains: 允许的企业域名列表
        """
        domain = self.get_domain()
        if corporate_domains:
            return domain.lower() in [d.lower() for d in corporate_domains]
        return False

    def __str__(self) -> str:
        return self.value

    def __eq__(self, other) -> bool:
        if isinstance(other, Email):
            return self.value.lower() == other.value.lower()
        return False

    def __hash__(self) -> int:
        return hash(self.value.lower())


class Password(BaseModel):
    """
    密码值对象

    提供密码强度验证功能
    """
    value: str

    MIN_LENGTH: int = 8
    REQUIRE_UPPERCASE: bool = True
    REQUIRE_LOWERCASE: bool = True
    REQUIRE_DIGIT: bool = True
    REQUIRE_SPECIAL: bool = False

    @field_validator("value")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """验证密码强度"""
        errors = []

        if len(v) < cls.MIN_LENGTH:
            errors.append(f"密码长度至少{cls.MIN_LENGTH}位")

        if cls.REQUIRE_UPPERCASE and not any(c.isupper() for c in v):
            errors.append("密码必须包含大写字母")

        if cls.REQUIRE_LOWERCASE and not any(c.islower() for c in v):
            errors.append("密码必须包含小写字母")

        if cls.REQUIRE_DIGIT and not any(c.isdigit() for c in v):
            errors.append("密码必须包含数字")

        if cls.REQUIRE_SPECIAL and not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\?]", v):
            errors.append("密码必须包含特殊字符")

        if errors:
            raise ValueError("; ".join(errors))

        return v

    def get_strength_score(self) -> int:
        """
        计算密码强度分数（0-100）

        Returns:
            强度分数
        """
        score = 0
        length = len(self.value)

        # 长度贡献（最多30分）
        score += min(length * 3, 30)

        # 字符类型贡献（每种类型10分）
        if any(c.isupper() for c in self.value):
            score += 10
        if any(c.islower() for c in self.value):
            score += 10
        if any(c.isdigit() for c in self.value):
            score += 10
        if re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\?]", self.value):
            score += 10

        # 额外贡献（最多30分）
        if length >= 12:
            score += 10
        if length >= 16:
            score += 10
        if re.search(r"(.)\1{2,}", self.value):
            score -= 5  # 连续相同字符扣分

        return max(0, min(score, 100))

    def get_strength_level(self) -> str:
        """
        获取密码强度等级

        Returns:
            强度等级：weak, fair, good, strong
        """
        score = self.get_strength_score()
        if score < 40:
            return "weak"
        elif score < 60:
            return "fair"
        elif score < 80:
            return "good"
        else:
            return "strong"

    def __str__(self) -> str:
        return self.value


PortTypeLiteral = Literal["user", "factory", "admin", "dev"]


class PortType(BaseModel):
    """
    端口类型值对象

    提供端口类型验证和端口访问检查功能
    """
    value: PortTypeLiteral

    VALID_PORTS: tuple = ("user", "factory", "admin", "dev")

    @field_validator("value")
    @classmethod
    def validate_port_type(cls, v: str) -> str:
        """验证端口类型"""
        if v not in cls.VALID_PORTS:
            raise ValueError(f"无效的端口类型: {v}")
        return v

    @classmethod
    def from_string(cls, value: str) -> "PortType":
        """从字符串创建PortType"""
        if value not in cls.VALID_PORTS:
            raise ValueError(f"无效的端口类型: {value}")
        return cls(value=value)

    def is_user_port(self) -> bool:
        """是否用户端"""
        return self.value == "user"

    def is_factory_port(self) -> bool:
        """是否工厂端"""
        return self.value == "factory"

    def is_admin_port(self) -> bool:
        """是否管理端"""
        return self.value == "admin"

    def is_dev_port(self) -> bool:
        """是否开发端"""
        return self.value == "dev"

    def matches(self, other: "PortType") -> bool:
        """检查是否匹配另一个端口类型"""
        return self.value == other.value

    def __str__(self) -> str:
        return self.value

    def __eq__(self, other) -> bool:
        if isinstance(other, PortType):
            return self.value == other.value
        return False

    def __hash__(self) -> int:
        return hash(self.value)

