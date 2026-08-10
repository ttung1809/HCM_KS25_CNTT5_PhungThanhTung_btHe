from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.schemas.response import APIResponse
from app.services import product_service

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/", response_model=APIResponse)
def list_products(
    category_id: Optional[int] = Query(default=None),
    search: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    products = product_service.get_products(db, category_id, search, skip, limit)
    data = [ProductResponse.model_validate(p).model_dump() for p in products]
    return APIResponse(statusCode=200, error=None, message="Success", data=data)


@router.post("/", response_model=APIResponse, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = product_service.create_product(db, payload)
    data = ProductResponse.model_validate(product).model_dump()
    return APIResponse(statusCode=201, error=None, message="Product created", data=data)


@router.put("/{id}", response_model=APIResponse)
def update_product(id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
    product = product_service.update_product(db, id, payload)
    data = ProductResponse.model_validate(product).model_dump()
    return APIResponse(statusCode=200, error=None, message="Product updated", data=data)
