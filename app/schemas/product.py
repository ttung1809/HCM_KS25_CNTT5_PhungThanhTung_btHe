from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

from app.schemas.category import CategoryResponse


class ProductCreate(BaseModel):
    product_code: str = Field(..., min_length=4, max_length=10)
    name: str = Field(..., min_length=2, max_length=100)
    price: float = Field(..., gt=0)
    stock_quantity: int = Field(..., ge=0)
    category_id: int


class ProductUpdate(BaseModel):
    price: Optional[float] = Field(default=None, gt=0)
    stock_quantity: Optional[int] = Field(default=None, ge=0)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_code: str
    name: str
    price: float
    stock_quantity: int
    category_id: int
    category: Optional[CategoryResponse] = None
