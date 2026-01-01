"""
SDS平台通用工具函数
"""

import secrets
import string
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Type, TypeVar
from bson import ObjectId
from pydantic import BaseModel


def generate_random_string(length: int = 32) -> str:
    """
    生成指定长度的随机字符串

    Args:
        length: 字符串长度

    Returns:
        随机字符串
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_secure_password(length: int = 16) -> str:
    """
    生成安全的随机密码

    Args:
        length: 密码长度

    Returns:
        随机密码
    """
    # 确保包含各类字符
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    while True:
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.isupper() for c in password) and
            any(c.islower() for c in password) and
            any(c.isdigit() for c in password)):
            return password


def generate_order_no(prefix: str = "ORD") -> str:
    """
    生成订单号

    Args:
        prefix: 订单号前缀

    Returns:
        订单号
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    random_part = generate_random_string(6).upper()
    return f"{prefix}{timestamp}{random_part}"


def generate_factory_code() -> str:
    """
    生成工厂代码

    Returns:
        工厂代码
    """
    return f"FAC{generate_random_string(8).upper()}"


def now_utc() -> datetime:
    """获取当前UTC时间"""
    return datetime.now(timezone.utc)


def now_cst() -> datetime:
    """获取当前中国标准时间"""
    return datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=8)))


def utc_to_cst(utc_time: datetime) -> datetime:
    """
    UTC时间转换为中国标准时间

    Args:
        utc_time: UTC时间

    Returns:
        中国标准时间
    """
    return utc_time.astimezone(timezone(timedelta(hours=8)))


class DictToModelConverter:
    """字典到Pydantic模型转换器"""

    @staticmethod
    def convert(data: Dict[str, Any], model_class: Type[BaseModel]) -> BaseModel:
        """
        将字典转换为Pydantic模型

        Args:
            data: 源字典
            model_class: 目标模型类

        Returns:
            模型实例
        """
        return model_class(**data)


def sanitize_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    清理字典，移除None值和空字符串

    Args:
        data: 源字典

    Returns:
        清理后的字典
    """
    return {k: v for k, v in data.items() if v is not None and v != ""}


def paginate(
    items: list,
    page: int = 1,
    page_size: int = 20
) -> Dict[str, Any]:
    """
    分页处理

    Args:
        items: 全部数据列表
        page: 当前页码（从1开始）
        page_size: 每页数量

    Returns:
        分页结果字典
    """
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": items[start:end],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }


def object_id_to_str(data: Any) -> Any:
    """
    递归转换ObjectId为字符串

    Args:
        data: 待转换的数据

    Returns:
        转换后的数据
    """
    if isinstance(data, dict):
        return {k: object_id_to_str(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [object_id_to_str(item) for item in data]
    elif isinstance(data, ObjectId):
        return str(data)
    else:
        return data


def str_to_object_id(id_str: str) -> Optional[ObjectId]:
    """
    将字符串转换为ObjectId

    Args:
        id_str: ID字符串

    Returns:
        ObjectId或None
    """
    try:
        return ObjectId(id_str)
    except Exception:
        return None


def validate_object_id(id_str: str) -> bool:
    """
    验证字符串是否为有效的ObjectId

    Args:
        id_str: ID字符串

    Returns:
        是否有效
    """
    return str_to_object_id(id_str) is not None


T = TypeVar('T', bound=BaseModel)


def model_to_dict(model: BaseModel, exclude_none: bool = True) -> Dict[str, Any]:
    """
    将Pydantic模型转换为字典

    Args:
        model: Pydantic模型实例
        exclude_none: 是否排除None值

    Returns:
        字典
    """
    if exclude_none:
        return model.model_dump(exclude_none=True)
    return model.model_dump()


def create_response(
    data: Any = None,
    message: str = "success",
    code: int = 0
) -> Dict[str, Any]:
    """
    创建标准响应

    Args:
        data: 响应数据
        message: 消息
        code: 状态码

    Returns:
        响应字典
    """
    response = {
        "code": code,
        "message": message
    }
    if data is not None:
        response["data"] = data
    return response

