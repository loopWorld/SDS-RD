"""
SDS平台端口配置模块
定义各端口的配置信息和功能特性
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class PortConfig(BaseModel):
    """端口配置"""
    name: str = Field(..., description="端口名称")
    code: str = Field(..., description="端口代码")
    description: str = Field(..., description="端口描述")
    required_permission: Optional[str] = Field(None, description="所需权限")
    features: List[str] = Field(default_factory=list, description="功能特性")
    subaccount_allowed: bool = Field(True, description="是否允许创建子账号")
    max_subaccounts: int = Field(10, description="最大子账号数量")
    token_expiry_hours: int = Field(24, description="Token过期时间（小时）")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "用户端",
                "code": "user",
                "description": "用户日常管理、订单提交、店铺绑定",
                "required_permission": "portal:user",
                "features": ["店铺管理", "订单提交", "记账功能", "模板设计"],
                "subaccount_allowed": True,
                "max_subaccounts": 10,
                "token_expiry_hours": 24
            }
        }


# 各端口默认配置
PORT_CONFIGS: Dict[str, PortConfig] = {
    "user": PortConfig(
        name="用户端",
        code="user",
        description="用户日常管理、订单提交、店铺绑定",
        required_permission="portal:user",
        features=["店铺管理", "订单提交", "记账功能", "模板设计"],
        subaccount_allowed=True,
        max_subaccounts=10,
        token_expiry_hours=24
    ),
    "factory": PortConfig(
        name="工厂端",
        code="factory",
        description="接收订单、生产管理、多工厂关联",
        required_permission="portal:factory",
        features=["订单接收", "生产管理", "多工厂关联"],
        subaccount_allowed=True,
        max_subaccounts=20,
        token_expiry_hours=24
    ),
    "admin": PortConfig(
        name="管理端",
        code="admin",
        description="模板管理、产品管理、系统监控",
        required_permission="portal:admin",
        features=["模板管理", "产品管理", "订单监控", "工厂监控"],
        subaccount_allowed=True,
        max_subaccounts=5,
        token_expiry_hours=12
    ),
    "dev": PortConfig(
        name="开发端",
        code="dev",
        description="账号分析、异常处理、系统调试",
        required_permission="portal:dev",
        features=["账号分析", "异常处理", "系统调试", "权限管理"],
        subaccount_allowed=True,
        max_subaccounts=3,
        token_expiry_hours=8
    )
}


def get_port_config(port_type: str) -> Optional[PortConfig]:
    """获取指定端口的配置"""
    return PORT_CONFIGS.get(port_type)


def get_all_ports() -> List[str]:
    """获取所有端口代码列表"""
    return list(PORT_CONFIGS.keys())


def validate_port_type(port_type: str) -> bool:
    """验证端口类型是否有效"""
    return port_type in PORT_CONFIGS


def get_port_display_name(port_type: str) -> str:
    """获取端口的显示名称"""
    config = get_port_config(port_type)
    return config.name if config else port_type


class PortAccessValidator:
    """端口访问验证器"""

    # 主账号默认可以访问的端口
    MAIN_ACCOUNT_ALLOWED_PORTS = {"user", "factory"}

    # 管理员可以访问的端口
    ADMIN_ALLOWED_PORTS = {"user", "factory", "admin"}

    # 开发者可以访问的端口
    DEV_ALLOWED_PORTS = {"user", "factory", "admin", "dev"}

    @classmethod
    def can_main_account_access(cls, port_type: str) -> bool:
        """检查主账号是否可以访问指定端口"""
        return port_type in cls.MAIN_ACCOUNT_ALLOWED_PORTS

    @classmethod
    def can_admin_access(cls, port_type: str) -> bool:
        """检查管理员是否可以访问指定端口"""
        return port_type in cls.ADMIN_ALLOWED_PORTS

    @classmethod
    def can_dev_access(cls, port_type: str) -> bool:
        """检查开发者是否可以访问指定端口"""
        return port_type in cls.DEV_ALLOWED_PORTS

    @classmethod
    def get_allowed_ports(cls, port_type: str, is_subaccount: bool = False) -> List[str]:
        """
        获取允许访问的端口列表

        Args:
            port_type: 用户当前的端口类型
            is_subaccount: 是否为子账号

        Returns:
            允许访问的端口列表
        """
        if is_subaccount:
            # 子账号只能访问其所属端口
            return [port_type] if port_type in PORT_CONFIGS else []

        # 主账号根据端口类型确定权限
        if port_type == "admin":
            return list(cls.ADMIN_ALLOWED_PORTS)
        elif port_type == "dev":
            return list(cls.DEV_ALLOWED_PORTS)
        else:
            return list(cls.MAIN_ACCOUNT_ALLOWED_PORTS)

    @classmethod
    def validate_access(cls, user_port_type: str, target_port: str, is_subaccount: bool) -> bool:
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

