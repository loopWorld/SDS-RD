"""
SDS平台用户仓储接口
领域层抽象接口定义
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.user import User


class UserRepository(ABC):
    """用户仓储接口（抽象基类）"""

    @abstractmethod
    async def create(self, user: User) -> User:
        """创建用户"""
        pass

    @abstractmethod
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        pass

    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        pass

    @abstractmethod
    async def get_by_wechat_openid(self, openid: str) -> Optional[User]:
        """根据微信OpenID获取用户"""
        pass

    @abstractmethod
    async def update(self, user: User) -> User:
        """更新用户"""
        pass

    @abstractmethod
    async def delete(self, user_id: str) -> bool:
        """删除用户（软删除）"""
        pass

    @abstractmethod
    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: dict = None
    ) -> List[User]:
        """获取用户列表"""
        pass

    @abstractmethod
    async def count(self, filters: dict = None) -> int:
        """统计用户数量"""
        pass

    @abstractmethod
    async def get_subaccounts(
        self,
        parent_id: str,
        port_type: str = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[User]:
        """获取主账号的子账号列表"""
        pass

    @abstractmethod
    async def count_subaccounts_by_port(
        self,
        parent_id: str,
        port_type: str
    ) -> int:
        """统计主账号在指定端口的子账号数量"""
        pass

    @abstractmethod
    async def get_by_port_type(
        self,
        port_type: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[User]:
        """根据端口类型获取用户列表"""
        pass

    @abstractmethod
    async def deactivate(self, user_id: str) -> bool:
        """停用用户"""
        pass

    @abstractmethod
    async def activate(self, user_id: str) -> bool:
        """激活用户"""
        pass

    @abstractmethod
    async def update_login_info(self, user_id: str) -> bool:
        """更新登录信息"""
        pass

