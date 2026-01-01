"""
SDS平台统一响应格式
"""

from typing import Any, Dict, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field
from enum import Enum


class ResponseCode(int, Enum):
    """响应状态码枚举"""
    SUCCESS = 0
    ERROR = 1


class BaseResponse(BaseModel):
    """基础响应模型"""
    code: int = Field(default=0, description="状态码")
    message: str = Field(default="success", description="消息")


class DataResponse(BaseResponse):
    """数据响应模型"""
    data: Any = Field(default=None, description="数据")


class PaginationMeta(BaseModel):
    """分页元信息"""
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total: int = Field(..., description="总数量")
    total_pages: int = Field(..., description="总页数")


class PaginatedDataResponse(BaseResponse):
    """分页数据响应模型"""
    data: List[Any] = Field(default_factory=list, description="数据列表")
    meta: PaginationMeta = Field(..., description="分页信息")


class SuccessResponse(BaseModel):
    """成功响应"""
    success: bool = True
    message: str = "操作成功"
    data: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    code: int = 1
    message: str = "操作失败"
    details: Optional[Dict[str, Any]] = None


# 响应工厂函数
def success_response(
    data: Any = None,
    message: str = "success",
    code: int = 0
) -> Dict[str, Any]:
    """
    创建成功响应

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


def error_response(
    message: str = "error",
    code: int = 1,
    details: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    创建错误响应

    Args:
        message: 错误消息
        code: 错误码
        details: 详细信息

    Returns:
        响应字典
    """
    response = {
        "code": code,
        "message": message
    }
    if details:
        response["details"] = details
    return response


def paginated_response(
    items: List[Any],
    total: int,
    page: int,
    page_size: int,
    message: str = "success"
) -> Dict[str, Any]:
    """
    创建分页响应

    Args:
        items: 数据列表
        total: 总数量
        page: 当前页码
        page_size: 每页数量
        message: 消息

    Returns:
        响应字典
    """
    total_pages = (total + page_size - 1) // page_size
    return {
        "code": 0,
        "message": message,
        "data": items,
        "meta": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages
        }
    }


# 响应数据模型定义
class UserTokenResponse(BaseModel):
    """用户Token响应"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "Bearer"
    expires_in: int
    user_id: str
    username: str
    email: str
    user_type: str
    port_type: Optional[str] = None


class LoginResponse(BaseModel):
    """登录响应"""
    user_id: str
    username: str
    email: str
    user_type: str
    port_type: Optional[str] = None
    token: UserTokenResponse


class SubaccountResponse(BaseModel):
    """子账号响应"""
    id: str
    username: str
    email: str
    user_type: str = "subaccount"
    port_type: str
    permissions: List[str] = Field(default_factory=list)
    is_active: bool
    created_at: str


class SubaccountListResponse(BaseModel):
    """子账号列表响应"""
    subaccounts: List[SubaccountResponse]
    total: int


class OrderResponse(BaseModel):
    """订单响应"""
    id: str
    order_no: str
    user_id: str
    factory_ids: List[str]
    platform: str
    platform_order_no: Optional[str]
    status: str
    items: List[Dict[str, Any]]
    total_amount: float
    notes: Optional[str]
    created_by_port: str
    created_at: str
    updated_at: str


class OrderListResponse(BaseModel):
    """订单列表响应"""
    orders: List[OrderResponse]
    total: int
    page: int
    page_size: int


class FactoryResponse(BaseModel):
    """工厂响应"""
    id: str
    name: str
    code: str
    contact_person: str
    contact_phone: Optional[str]
    address: Optional[str]
    owner_user_id: str
    status: str
    created_at: str


class FactoryListResponse(BaseModel):
    """工厂列表响应"""
    factories: List[FactoryResponse]
    total: int


class PlatformResponse(BaseModel):
    """店铺响应"""
    id: str
    user_id: str
    platform_name: str
    platform_type: str
    shop_name: str
    shop_id: str
    is_active: bool
    bound_at: str


class PlatformListResponse(BaseModel):
    """店铺列表响应"""
    platforms: List[PlatformResponse]
    total: int


class TemplateResponse(BaseModel):
    """模板响应"""
    id: str
    name: str
    type: str
    fields: List[str]
    is_system: bool
    created_by: str
    created_at: str


class TemplateListResponse(BaseModel):
    """模板列表响应"""
    templates: List[TemplateResponse]
    total: int


class ProductResponse(BaseModel):
    """产品响应"""
    id: str
    name: str
    description: Optional[str]
    specifications: Dict[str, Any]
    base_price: float
    template_id: Optional[str]
    images: List[str]
    created_by: str
    created_at: str


class ProductListResponse(BaseModel):
    """产品列表响应"""
    products: List[ProductResponse]
    total: int


class AuditLogResponse(BaseModel):
    """审计日志响应"""
    id: str
    user_id: str
    user_port_type: Optional[str]
    action: str
    resource_type: str
    resource_id: Optional[str]
    details: Optional[Dict[str, Any]]
    ip_address: Optional[str]
    created_at: str


class AuditLogListResponse(BaseModel):
    """审计日志列表响应"""
    logs: List[AuditLogResponse]
    total: int

