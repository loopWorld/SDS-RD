"""
SDS平台管理端API
接口层 - 管理端相关API接口
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException

from src.application.use_cases.auth.create_subaccount import (
    CreateSubaccountUseCase,
    ListSubaccountsUseCase
)
from src.application.dto.subaccount_dto import (
    CreateSubaccountRequest,
    SubaccountListResponse,
    SubaccountResponse
)
from src.domain.entities.user import User
from src.interfaces.api.v1.dependencies import get_current_user


router = APIRouter(prefix="", tags=["管理端"])


# ==================== 子账号管理 ====================

@router.post(
    "/subaccounts",
    response_model=SubaccountResponse,
    status_code=201
)
async def create_admin_subaccount(
    request: CreateSubaccountRequest,
    current_user: User = Depends(get_current_user)
):
    """
    创建管理端子账号
    """
    if current_user.user_type != "main":
        raise HTTPException(status_code=403, detail="只有主账号可以创建子账号")

    use_case = CreateSubaccountUseCase()
    subaccount = await use_case.execute(
        parent_user=current_user,
        username=request.username,
        email=request.email,
        password=request.password,
        port_type="admin",
        permissions=request.permissions,
        assigned_factories=request.assigned_factories
    )

    return SubaccountResponse(
        id=subaccount.id,
        username=subaccount.username,
        email=subaccount.email,
        user_type=subaccount.user_type,
        port_type=subaccount.port_type,
        permissions=subaccount.permissions,
        assigned_factories=subaccount.assigned_factories,
        is_active=subaccount.is_active,
        created_at=subaccount.created_at.isoformat()
    )


@router.get("/subaccounts", response_model=SubaccountListResponse)
async def list_admin_subaccounts(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user)
):
    """
    获取管理端子账号列表
    """
    use_case = ListSubaccountsUseCase()
    result = await use_case.execute(
        parent_user_id=current_user.id,
        port_type="admin",
        page=page,
        page_size=page_size
    )

    return SubaccountListResponse(
        subaccounts=[
            SubaccountResponse(
                id=str(sa.id),
                username=sa.username,
                email=sa.email,
                user_type=sa.user_type,
                port_type=sa.port_type,
                permissions=sa.permissions,
                assigned_factories=sa.assigned_factories,
                is_active=sa.is_active,
                created_at=sa.created_at.isoformat()
            )
            for sa in result["subaccounts"]
        ],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"]
    )


# ==================== 模板管理 ====================

@router.post("/templates")
async def create_template(
    template_data: dict,
    current_user: User = Depends(get_current_user)
):
    """
    创建产品/设计模板
    """
    return {"message": "模板创建功能开发中"}


@router.get("/templates")
async def list_templates(
    current_user: User = Depends(get_current_user)
):
    """
    获取所有模板
    """
    return {"templates": []}


# ==================== 订单监控 ====================

@router.get("/orders")
async def list_all_orders(
    current_user: User = Depends(get_current_user)
):
    """
    查看所有订单
    """
    return {"orders": []}


# ==================== 工厂监控 ====================

@router.get("/factories")
async def list_all_factories(
    current_user: User = Depends(get_current_user)
):
    """
    查看所有工厂
    """
    return {"factories": []}

