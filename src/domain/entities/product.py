"""
SDS平台产品实体
"""

from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class Product(BaseModel):
    """
    产品实体

    Attributes:
        id: 产品ID
        name: 产品名称
        description: 产品描述
        specifications: 规格参数
        base_price: 基础价格
        template_id: 模板ID
        images: 图片列表
        created_by: 创建者ID
        created_at: 创建时间
        updated_at: 更新时间
    """
    id: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=200, description="产品名称")
    description: Optional[str] = Field(None, description="产品描述")
    specifications: Dict[str, Any] = Field(
        default_factory=dict,
        description="规格参数"
    )
    base_price: float = Field(default=0.0, ge=0, description="基础价格")
    template_id: Optional[str] = Field(None, description="模板ID")
    images: List[str] = Field(default_factory=list, description="图片列表")
    created_by: str = Field(..., description="创建者ID")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def update_specifications(self, specs: Dict[str, Any]) -> None:
        """更新规格参数"""
        self.specifications.update(specs)
        self.updated_at = datetime.utcnow()

    def add_image(self, image_url: str) -> None:
        """添加图片"""
        if image_url not in self.images:
            self.images.append(image_url)
            self.updated_at = datetime.utcnow()

    def remove_image(self, image_url: str) -> bool:
        """移除图片"""
        if image_url in self.images:
            self.images.remove(image_url)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def set_price(self, price: float) -> None:
        """设置价格"""
        self.base_price = max(0, price)
        self.updated_at = datetime.utcnow()

    def apply_template(self, template_id: str) -> None:
        """应用模板"""
        self.template_id = template_id
        self.updated_at = datetime.utcnow()

    def has_images(self) -> bool:
        """是否有图片"""
        return len(self.images) > 0

    def image_count(self) -> int:
        """获取图片数量"""
        return len(self.images)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }

