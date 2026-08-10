from typing import Optional, List

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.product import ProductModel
from app.models.category import CategoryModel
from app.schemas.product import ProductCreate, ProductUpdate


def get_products(
    db: Session,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> List[ProductModel]:
    query = db.query(ProductModel).options(joinedload(ProductModel.category))

    if category_id is not None:
        query = query.filter(ProductModel.category_id == category_id)

    if search:
        query = query.filter(ProductModel.name.ilike(f"%{search}%"))

    return query.offset(skip).limit(limit).all()


def create_product(db: Session, payload: ProductCreate) -> ProductModel:
    existing = (
        db.query(ProductModel)
        .filter(ProductModel.product_code == payload.product_code.strip().upper())
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="product_code already exists")

    category = db.query(CategoryModel).filter(CategoryModel.id == payload.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="category_id not found")

    product = ProductModel(
        product_code=payload.product_code.strip().upper(),
        name=payload.name,
        price=payload.price,
        stock_quantity=payload.stock_quantity,
        category_id=payload.category_id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, payload: ProductUpdate) -> ProductModel:
    product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Not Found")

    if payload.price is not None:
        product.price = payload.price
    if payload.stock_quantity is not None:
        product.stock_quantity = payload.stock_quantity

    db.commit()
    db.refresh(product)
    return product
