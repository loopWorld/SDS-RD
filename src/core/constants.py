"""
SDS平台常量定义
包含端口类型、用户类型、订单状态等枚举和常量
"""

from enum import Enum
from typing import Literal


# ==================== 端口类型常量 ====================

class PortType(str, Enum):
    """端口类型枚举"""
    USER = "user"
    FACTORY = "factory"
    ADMIN = "admin"
    DEV = "dev"

    @classmethod
    def values(cls) -> list[str]:
        """获取所有端口类型值"""
        return [member.value for member in cls]

    @classmethod
    def is_valid(cls, value: str) -> bool:
        """检查值是否为有效端口类型"""
        return value in cls.values()

    @classmethod
    def from_string(cls, value: str) -> "PortType":
        """从字符串获取端口类型"""
        if cls.is_valid(value):
            return cls(value)
        raise ValueError(f"无效的端口类型: {value}")


PortTypeLiteral = Literal["user", "factory", "admin", "dev"]
PortTypeWithNone = PortTypeLiteral | None


# ==================== 用户类型常量 ====================

class UserType(str, Enum):
    """用户类型枚举"""
    MAIN = "main"          # 主账号
    SUBACCOUNT = "subaccount"  # 子账号


# ==================== 订单状态常量 ====================

class OrderStatus(str, Enum):
    """订单状态枚举"""
    PENDING = "pending"       # 待处理
    PROCESSING = "processing" # 处理中
    COMPLETED = "completed"   # 已完成
    CANCELLED = "cancelled"   # 已取消

    @classmethod
    def values(cls) -> list[str]:
        """获取所有订单状态值"""
        return [member.value for member in cls]


# ==================== 工厂状态常量 ====================

class FactoryStatus(str, Enum):
    """工厂状态枚举"""
    ACTIVE = "active"       # 活跃
    INACTIVE = "inactive"   # 非活跃
    SUSPENDED = "suspended" # 暂停


# ==================== 模板类型常量 ====================

class TemplateType(str, Enum):
    """模板类型枚举"""
    PRODUCT = "product"     # 产品模板
    DESIGN = "design"       # 设计模板
    ORDER = "order"         # 订单模板


# ==================== 混合模式常量 ====================

class BlendMode(str, Enum):
    """混合模式枚举（用于图像处理等）"""
    NORMAL = "normal"
    MULTIPLY = "multiply"
    SCREEN = "screen"
    OVERLAY = "overlay"
    DARKEN = "darken"
    LIGHTEN = "lighten"
    COLOR_DODGE = "color_dodge"
    COLOR_BURN = "color_burn"
    HARD_LIGHT = "hard_light"
    SOFT_LIGHT = "soft_light"
    DIFFERENCE = "difference"
    EXCLUSION = "exclusion"
    HUE = "hue"
    SATURATION = "saturation"
    COLOR = "color"
    LUMINOSITY = "luminosity"
    PASS_THROUGH = "pass_through"


# ==================== 权限常量 ====================

class Permission(str, Enum):
    """系统权限枚举"""
    # 基础权限
    USER_READ = "user:read"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    # 订单权限
    ORDER_READ = "order:read"
    ORDER_CREATE = "order:create"
    ORDER_UPDATE = "order:update"
    ORDER_DELETE = "order:delete"

    # 工厂权限
    FACTORY_READ = "factory:read"
    FACTORY_CREATE = "factory:create"
    FACTORY_UPDATE = "factory:update"
    FACTORY_DELETE = "factory:delete"

    # 产品权限
    PRODUCT_READ = "product:read"
    PRODUCT_CREATE = "product:create"
    PRODUCT_UPDATE = "product:update"
    PRODUCT_DELETE = "product:delete"

    # 模板权限
    TEMPLATE_READ = "template:read"
    TEMPLATE_CREATE = "template:create"
    TEMPLATE_UPDATE = "template:update"
    TEMPLATE_DELETE = "template:delete"

    # 子账号权限
    SUBACCOUNT_READ = "subaccount:read"
    SUBACCOUNT_CREATE = "subaccount:create"
    SUBACCOUNT_UPDATE = "subaccount:update"
    SUBACCOUNT_DELETE = "subaccount:delete"

    # 店铺权限
    PLATFORM_READ = "platform:read"
    PLATFORM_CREATE = "platform:create"
    PLATFORM_UPDATE = "platform:update"
    PLATFORM_DELETE = "platform:delete"

    # 管理权限
    ADMIN_READ = "admin:read"
    ADMIN_WRITE = "admin:write"

    # 开发权限
    DEV_READ = "dev:read"
    DEV_WRITE = "dev:write"

    @classmethod
    def values(cls) -> list[str]:
        """获取所有权限值"""
        return [member.value for member in cls]


# ==================== 端口权限常量 ====================

PORT_PERMISSIONS: dict[str, list[str]] = {
    "user": [
        Permission.PLATFORM_READ.value,
        Permission.PLATFORM_CREATE.value,
        Permission.ORDER_READ.value,
        Permission.ORDER_CREATE.value,
        Permission.SUBACCOUNT_READ.value,
        Permission.SUBACCOUNT_CREATE.value,
    ],
    "factory": [
        Permission.ORDER_READ.value,
        Permission.ORDER_UPDATE.value,
        Permission.FACTORY_READ.value,
        Permission.FACTORY_UPDATE.value,
        Permission.SUBACCOUNT_READ.value,
        Permission.SUBACCOUNT_CREATE.value,
    ],
    "admin": [
        Permission.PRODUCT_READ.value,
        Permission.PRODUCT_CREATE.value,
        Permission.TEMPLATE_READ.value,
        Permission.TEMPLATE_CREATE.value,
        Permission.TEMPLATE_UPDATE.value,
        Permission.ORDER_READ.value,
        Permission.FACTORY_READ.value,
        Permission.SUBACCOUNT_READ.value,
        Permission.SUBACCOUNT_CREATE.value,
    ],
    "dev": [
        Permission.USER_READ.value,
        Permission.ADMIN_READ.value,
        Permission.DEV_READ.value,
        Permission.DEV_WRITE.value,
    ]
}


# ==================== 默认角色常量 ====================

DEFAULT_ROLES: dict[str, dict] = {
    "user_main": {
        "name": "主账号",
        "code": "user_main",
        "description": "用户端主账号",
        "port_type": "user",
        "permissions": PORT_PERMISSIONS["user"] + [
            Permission.ORDER_UPDATE.value,
        ],
    },
    "user_subaccount": {
        "name": "子账号",
        "code": "user_subaccount",
        "description": "用户端子账号",
        "port_type": "user",
        "permissions": PORT_PERMISSIONS["user"],
    },
    "factory_main": {
        "name": "工厂主账号",
        "code": "factory_main",
        "description": "工厂端主账号",
        "port_type": "factory",
        "permissions": PORT_PERMISSIONS["factory"],
    },
    "factory_worker": {
        "name": "工厂员工",
        "code": "factory_worker",
        "description": "工厂端员工账号",
        "port_type": "factory",
        "permissions": [
            Permission.ORDER_READ.value,
            Permission.ORDER_UPDATE.value,
        ],
    },
    "admin": {
        "name": "管理员",
        "code": "admin",
        "description": "系统管理员",
        "port_type": "admin",
        "permissions": PORT_PERMISSIONS["admin"],
    },
    "dev": {
        "name": "开发者",
        "code": "dev",
        "description": "开发人员",
        "port_type": "dev",
        "permissions": PORT_PERMISSIONS["dev"],
    },
}


# ==================== 时间格式常量 ====================

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
ISO8601_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


# ==================== 集合名称常量 ====================

COLLECTIONS = {
    "users": "users",
    "roles": "roles",
    "subaccounts": "subaccounts",
    "orders": "orders",
    "factories": "factories",
    "platforms": "platforms",
    "templates": "templates",
    "products": "products",
    "audit_logs": "audit_logs",
}


# ==================== 分页常量 ====================

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


# ==================== Token常量 ====================

TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"
TOKEN_TYPE_BEARER = "Bearer"


# ==================== 响应状态码常量 ====================

class ResponseCode(int, Enum):
    """响应状态码枚举"""
    SUCCESS = 0
    ERROR = 1
    VALIDATION_ERROR = 1001
    AUTH_ERROR = 1002
    PERMISSION_ERROR = 1003
    NOT_FOUND = 1004
    CONFLICT = 1005
    RATE_LIMIT = 1006
    SERVER_ERROR = 5000


# ==================== 端口访问控制常量 ====================

MAIN_ACCOUNT_DEFAULT_PORTS: list[str] = ["user", "factory"]

ADMIN_ALL_PORTS: list[str] = ["user", "factory", "admin"]

DEV_ALL_PORTS: list[str] = ["user", "factory", "admin", "dev"]

