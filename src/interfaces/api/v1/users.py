"""
SDS平台用户端API
接口层 - 用户端相关API接口
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId

from src.application.use_cases.auth.create_subaccount import (
    CreateSubaccountUseCase,
    UpdateSubaccountUseCase,
    DeleteSubaccountUseCase,
    ListSubaccountsUseCase,
    AssignFactoryToSubaccountUseCase,
    RevokeFactoryFromSubaccountUseCase
)
from src.application.dto.subaccount_dto import (
    CreateSubaccountRequest,
    UpdateSubaccountRequest,
    CreateSubaccountResponse,
    SubaccountListResponse,
    SubaccountResponse
)
from src.domain.entities.user import User
from src.interfaces.api.v1.dependencies import get_current_user
from src.common.exceptions import AuthorizationError, NotFoundError


router = APIRouter(prefix="", tags=["用户端"])


# ==================== 子账号管理 ====================

@router.post(
    "/subaccounts",
    response_model=CreateSubaccountResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"description": "参数错误"},
        403: {"description": "无权操作"},
        409: {"description": "子账号已存在"}
    }
)
async def create_subaccount(
    request: CreateSubaccountRequest,
    current_user: User = Depends(get_current_user)
):
    """
    创建用户端子账号

    - 主账号可以在用户端创建子账号
    - 子账号只能在用户端登录
    - 端口隔离：用户端子账号无法登录其他端口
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
        port_type="user",  # 用户端子账号
        permissions=request.permissions,
        assigned_factories=request.assigned_factories
    )

    return CreateSubaccountResponse(
        id=subaccount.id,
        username=subaccount.username,
        email=subaccount.email,
        port_type=subaccount.port_type
    )


@router.get(
    "/subaccounts",
    response_model=SubaccountListResponse
)
async def list_subaccounts(
    port_type: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user)
):
    """
    获取用户端子账号列表

    - 主账号获取自己的子账号列表
    - 可按端口类型筛选
    """
    use_case = ListSubaccountsUseCase()
    result = await use_case.execute(
        parent_user_id=current_user.id,
        port_type=port_type or "user",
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


@router.get(
    "/subaccounts/{subaccount_id}",
    response_model=SubaccountResponse,
    responses={
        404: {"description": "子账号不存在"}
    }
)
async def get_subaccount(
    subaccount_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    获取子账号详情
    """
    from src.infrastructure.database.repositories.subaccount_repository_impl import (
        SubaccountRepositoryImpl
    )
    repo = SubaccountRepositoryImpl()
    subaccount = await repo.get_by_id(subaccount_id)

    if not subaccount:
        raise HTTPException(status_code=404, detail="子账号不存在")

    if subaccount.parent_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权查看此子账号")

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


@router.put(
    "/subaccounts/{subaccount_id}",
    response_model=SubaccountResponse,
    responses={
        403: {"description": "无权操作"},
        404: {"description": "子账号不存在"}
    }
)
async def update_subaccount(
    subaccount_id: str,
    request: UpdateSubaccountRequest,
    current_user: User = Depends(get_current_user)
):
    """
    更新子账号
    """
    use_case = UpdateSubaccountUseCase()
    subaccount = await use_case.execute(
        subaccount_id=subaccount_id,
        parent_user_id=current_user.id,
        permissions=request.permissions,
        is_active=request.is_active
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


@router.delete(
    "/subaccounts/{subaccount_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        403: {"description": "无权操作"},
        404: {"description": "子账号不存在"}
    }
)
async def delete_subaccount(
    subaccount_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    删除子账号
    """
    use_case = DeleteSubaccountUseCase()
    await use_case.execute(
        subaccount_id=subaccount_id,
        parent_user_id=current_user.id
    )


# ==================== 店铺管理 ====================

@router.post("/platforms/bind")
async def bind_platform(
    platform_data: dict,
    current_user: User = Depends(get_current_user)
):
    """
    绑定第三方平台店铺
    """
    # TODO: 实现店铺绑定逻辑
    return {"message": "店铺绑定功能开发中"}


@router.get("/platforms")
async def list_platforms(
    current_user: User = Depends(get_current_user)
):
    """
    获取已绑定店铺列表
    """
    # TODO: 实现店铺列表逻辑
    return {"platforms": []}


# ==================== 订单管理 ====================

@router.post("/orders")
async def create_order(
    order_data: dict,
    current_user: User = Depends(get_current_user)
):
    """
    创建订单
    """
    # TODO: 实现订单创建逻辑
    return {"message": "订单创建功能开发中"}


@router.get("/orders")
async def list_orders(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user)
):
    """
    获取订单列表
    """
    # TODO: 实现订单列表逻辑
    return {"orders": [], "total": 0}


# ==================== 记账功能 ====================

@router.post("/ledger")
async def add_ledger_record(
    record_data: dict,
    current_user: User = Depends(get_current_user)
):
    """
    记一笔
    """
    # TODO: 实现记账逻辑
    return {"message": "记账功能开发中"}


@router.get("/ledger")
async def list_ledger_records(
    current_user: User = Depends(get_current_user)
):
    """
    获取记账记录列表
    """
    # TODO: 实现记账列表逻辑
    return {"records": []}

