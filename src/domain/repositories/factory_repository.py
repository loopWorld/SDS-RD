"""
SDS平台工厂仓储接口
领域层抽象接口定义
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.factory import Factory
from src.core.constants import FactoryStatus


class FactoryRepository(ABC):
    """工厂仓储接口（抽象基类）"""

    @abstractmethod
    async def create(self, factory: Factory) -> Factory:
        """创建工厂"""
        pass

    @abstractmethod
    async def get_by_id(self, factory_id: str) -> Optional[Factory]:
        """根据ID获取工厂"""
        pass

    @abstractmethod
    async def get_by_code(self, code: str) -> Optional[Factory]:
        """根据代码获取工厂"""
        pass

    @abstractmethod
    async def update(self, factory: Factory) -> Factory:
        """更新工厂"""
        pass

    @abstractmethod
    async def delete(self, factory_id: str) -> bool:
        """删除工厂"""
        pass

    @abstractmethod
    async def list(
        self,
        owner_user_id: str = None,
        status: FactoryStatus = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取工厂列表"""
        pass

    @abstractmethod
    async def count(
        self,
        owner_user_id: str = None,
        status: FactoryStatus = None
    ) -> int:
        """统计工厂数量"""
        pass

    @abstractmethod
    async def get_by_owner(
        self,
        owner_user_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取指定用户的所有工厂"""
        pass

    @abstractmethod
    async def get_by_subaccount(
        self,
        subaccount_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取分配给子账号的工厂列表"""
        pass

    @abstractmethod
    async def assign_subaccount(
        self,
        factory_id: str,
        subaccount_id: str
    ) -> bool:
        """分配子账号"""
        pass

    @abstractmethod
    async def revoke_subaccount(
        self,
        factory_id: str,
        subaccount_id: str
    ) -> bool:
        """撤销子账号分配"""
        pass

    @abstractmethod
    async def update_status(
        self,
        factory_id: str,
        status: FactoryStatus
    ) -> bool:
        """更新工厂状态"""
        pass

    @abstractmethod
    async def get_active_factories(
        self,
        page: int = 1,
        page_size: int = 20
    ) -> List[Factory]:
        """获取活跃工厂列表"""
        pass

