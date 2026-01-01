"""
SDS平台开发端API
接口层 - 开发端相关API接口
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


router = APIRouter(prefix="", tags=["开发端"])


# ==================== 子账号管理 ====================

@router.post(
    "/subaccounts",
    response_model=SubaccountResponse,
    status_code=201
)
async def create_dev_subaccount(
    request: CreateSubaccountRequest,
    current_user: User = Depends(get_current_user)
):
    """
    创建开发端子账号
    """
    if current_user.user_type != "main":
        raise HTTPException(status_code=403, detail="只有主账号可以创建子账号")

    use_case = CreateSubaccountUseCase()
    subaccount = await use_case.execute(
        parent_user=current_user,
        username=request.username,
        email=request.email,
        password=request.password,
        port_type="dev",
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
async def list_dev_subaccounts(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user)
):
    """
    获取开发端子账号列表
    """
    use_case = ListSubaccountsUseCase()
    result = await use_case.execute(
        parent_user_id=current_user.id,
        port_type="dev",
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


# ==================== 账号管理 ====================

@router.get("/accounts")
async def list_all_accounts(
    current_user: User = Depends(get_current_user)
):
    """
    查看所有账号
    """
    return {"accounts": []}


# ==================== 系统监控 ====================

@router.get("/exceptions")
async def list_exceptions(
    current_user: User = Depends(get_current_user)
):
    """
    查看系统异常
    """
    return {"exceptions": []}


@router.get("/metrics")
async def get_system_metrics(
    current_user: User = Depends(get_current_user)
):
    """
    查看系统运行指标
    """
    return {
        "cpu_usage": 0,
        "memory_usage": 0,
        "active_users": 0,
        "requests_per_minute": 0
    }

