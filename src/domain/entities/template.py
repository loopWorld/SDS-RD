"""
SDS平台模板实体
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from src.core.constants import TemplateType


class Template(BaseModel):
    """
    模板实体

    Attributes:
        id: 模板ID
        name: 模板名称
        type: 模板类型
        content: 模板内容
        fields: 字段列表
        is_system: 是否系统模板
        created_by: 创建者ID
        created_at: 创建时间
    """
    id: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=100, description="模板名称")
    type: TemplateType = Field(..., description="模板类型")
    content: Dict[str, Any] = Field(default_factory=dict, description="模板内容")
    fields: List[str] = Field(default_factory=list, description="字段列表")
    is_system: bool = Field(default=False, description="是否系统模板")
    created_by: str = Field(..., description="创建者ID")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def update_content(self, content: Dict[str, Any]) -> None:
        """更新模板内容"""
        self.content = content
        self.updated_at = datetime.utcnow()

    def add_field(self, field: str) -> bool:
        """添加字段"""
        if field not in self.fields:
            self.fields.append(field)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def remove_field(self, field: str) -> bool:
        """移除字段"""
        if field in self.fields:
            self.fields.remove(field)
            self.updated_at = datetime.utcnow()
            return True
        return False

    def is_product_template(self) -> bool:
        """是否产品模板"""
        return self.type == TemplateType.PRODUCT

    def is_design_template(self) -> bool:
        """是否设计模板"""
        return self.type == TemplateType.DESIGN

    def is_order_template(self) -> bool:
        """是否订单模板"""
        return self.type == TemplateType.ORDER

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

