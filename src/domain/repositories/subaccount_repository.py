"""
SDS平台子账号仓储接口
领域层抽象接口定义
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.subaccount import Subaccount


class SubaccountRepository(ABC):
    """子账号仓储接口（抽象基类）"""

    @abstractmethod
    async def create(self, subaccount: Subaccount) -> Subaccount:
        """创建子账号"""
        pass

    @abstractmethod
    async def get_by_id(self, subaccount_id: str) -> Optional[Subaccount]:
        """根据ID获取子账号"""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[Subaccount]:
        """根据邮箱获取子账号"""
        pass

    @abstractmethod
    async def get_by_username_and_parent(
        self,
        username: str,
        parent_id: str
    ) -> Optional[Subaccount]:
        """根据用户名和父账号获取子账号"""
        pass

    @abstractmethod
    async def update(self, subaccount: Subaccount) -> Subaccount:
        """更新子账号"""
        pass

    @abstractmethod
    async def delete(self, subaccount_id: str) -> bool:
        """删除子账号"""
        pass

    @abstractmethod
    async def list(
        self,
        parent_id: str,
        port_type: str = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[Subaccount]:
        """获取子账号列表"""
        pass

    @abstractmethod
    async def count(
        self,
        parent_id: str,
        port_type: str = None
    ) -> int:
        """统计子账号数量"""
        pass

    @abstractmethod
    async def get_by_port_type(
        self,
        parent_id: str,
        port_type: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Subaccount]:
        """根据端口类型获取子账号"""
        pass

    @abstractmethod
    async def count_by_port(
        self,
        parent_id: str,
        port_type: str
    ) -> int:
        """统计指定端口的子账号数量"""
        pass

    @abstractmethod
    async def assign_factory(
        self,
        subaccount_id: str,
        factory_id: str
    ) -> bool:
        """分配工厂给子账号"""
        pass

    @abstractmethod
    async def revoke_factory(
        self,
        subaccount_id: str,
        factory_id: str
    ) -> bool:
        """撤销子账号的工厂分配"""
        pass

    @abstractmethod
    async def get_factories(
        self,
        subaccount_id: str
    ) -> List[str]:
        """获取子账号分配的工厂列表"""
        pass

    @abstractmethod
    async def deactivate(self, subaccount_id: str) -> bool:
        """停用子账号"""
        pass

    @abstractmethod
    async def activate(self, subaccount_id: str) -> bool:
        """激活子账号"""
        pass

