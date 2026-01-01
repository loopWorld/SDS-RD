"""
SDS平台子账号DTO
应用层 - 子账号相关数据传输对象
"""

from typing import Optional, List, Literal
from pydantic import BaseModel, Field, EmailStr


# ==================== 请求DTO ====================

PortType = Literal["user", "factory", "admin", "dev"]


class CreateSubaccountRequest(BaseModel):
    """创建子账号请求"""
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=8, description="密码")
    port_type: PortType = Field(..., description="端口类型")
    permissions: Optional[List[str]] = Field(default=None, description="权限列表")
    assigned_factories: Optional[List[str]] = Field(default=None, description="分配的工厂ID列表")


class UpdateSubaccountRequest(BaseModel):
    """更新子账号请求"""
    permissions: Optional[List[str]] = Field(default=None, description="权限列表")
    is_active: Optional[bool] = Field(default=None, description="是否激活")


class AssignFactoryRequest(BaseModel):
    """分配工厂请求"""
    factory_id: str = Field(..., description="工厂ID")


class DeleteSubaccountRequest(BaseModel):
    """删除子账号请求"""
    pass


# ==================== 响应DTO ====================

class SubaccountResponse(BaseModel):
    """子账号响应"""
    id: str = Field(..., description="子账号ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    user_type: str = Field(default="subaccount", description="用户类型")
    port_type: PortType = Field(..., description="端口类型")
    permissions: List[str] = Field(default_factory=list, description="权限列表")
    assigned_factories: List[str] = Field(default_factory=list, description="分配的工厂ID")
    is_active: bool = Field(..., description="是否激活")
    created_at: str = Field(..., description="创建时间")


class SubaccountListResponse(BaseModel):
    """子账号列表响应"""
    subaccounts: List[SubaccountResponse] = Field(..., description="子账号列表")
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")


class CreateSubaccountResponse(BaseModel):
    """创建子账号响应"""
    id: str = Field(..., description="子账号ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    port_type: PortType = Field(..., description="端口类型")
    message: str = Field(default="子账号创建成功", description="消息")


class AssignFactoryResponse(BaseModel):
    """分配工厂响应"""
    subaccount_id: str = Field(..., description="子账号ID")
    factory_id: str = Field(..., description="工厂ID")
    message: str = Field(default="工厂分配成功", description="消息")


class SubaccountDetailResponse(SubaccountResponse):
    """子账号详情响应（包含更多信息）"""
    parent_user_id: str = Field(..., description="主账号ID")
    updated_at: str = Field(..., description="更新时间")

