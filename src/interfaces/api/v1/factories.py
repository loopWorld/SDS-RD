"""
SDS平台工厂端API
接口层 - 工厂端相关API接口
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status

from src.application.use_cases.auth.create_subaccount import (
    CreateSubaccountUseCase,
    ListSubaccountsUseCase,
    UpdateSubaccountUseCase,
    DeleteSubaccountUseCase
)
from src.application.dto.subaccount_dto import (
    CreateSubaccountRequest,
    SubaccountListResponse,
    SubaccountResponse
)
from src.domain.entities.user import User
from src.interfaces.api.v1.dependencies import get_current_user


router = APIRouter(prefix="", tags=["工厂端"])


# ==================== 子账号管理 ====================

@router.post(
    "/subaccounts",
    response_model=SubaccountResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        403: {"description": "无权操作"},
        409: {"description": "子账号已存在"}
    }
)
async def create_factory_subaccount(
    request: CreateSubaccountRequest,
    current_user: User = Depends(get_current_user)
):
    """
    创建工厂端子账号

    - 主账号可以在工厂端创建子账号
    - 子账号只能在工厂端登录
    - 端口隔离：工厂端子账号无法登录其他端口
    - 工厂端子账号可以分配工厂
    """
    if current_user.user_type != "main":
        raise HTTPException(
            status_code=403,
            detail="只有主账号可以创建子账号"
        )

    use_case = CreateSubaccountUseCase()
    subaccount = await use_case.execute(
        parent_user=current_user,
        username=request.username,
        email=request.email,
        password=request.password,
        port_type="factory",  # 工厂端子账号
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


@router.get(
    "/subaccounts",
    response_model=SubaccountListResponse
)
async def list_factory_subaccounts(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user)
):
    """
    获取工厂端子账号列表
    """
    use_case = ListSubaccountsUseCase()
    result = await use_case.execute(
        parent_user_id=current_user.id,
        port_type="factory",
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


@router.put("/subaccounts/{subaccount_id}/factories")
async def assign_factories_to_subaccount(
    subaccount_id: str,
    factory_ids: List[str],
    current_user: User = Depends(get_current_user)
):
    """
    为工厂端子账号分配工厂
    """
    # TODO: 实现工厂分配逻辑
    return {"message": "工厂分配功能开发中"}


# ==================== 订单管理 ====================

@router.get("/orders")
async def list_factory_orders(
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user)
):
    """
    获取分配给本工厂的订单列表
    """
    # TODO: 实现订单列表逻辑
    return {"orders": [], "total": 0}


@router.put("/orders/{order_id}/status")
async def update_order_status(
    order_id: str,
    status_data: dict,
    current_user: User = Depends(get_current_user)
):
    """
    更新订单生产状态
    """
    # TODO: 实现订单状态更新逻辑
    return {"message": "订单状态更新功能开发中"}


# ==================== 生产进度 ====================

@router.get("/production")
async def get_production_progress(
    current_user: User = Depends(get_current_user)
):
    """
    查看生产进度
    """
    # TODO: 实现生产进度查询逻辑
    return {"progress": []}


# ==================== 工厂信息 ====================

@router.get("/info")
async def get_factory_info(
    current_user: User = Depends(get_current_user)
):
    """
    获取工厂详情
    """
    # TODO: 实现工厂信息查询逻辑
    return {"factory": None}

