from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.category import CategoryModel
from app.models.product import ProductModel


def delete_category(db: Session, category_id: int) -> None:
    category = db.query(CategoryModel).filter(CategoryModel.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Not Found")

    has_products = (
        db.query(ProductModel).filter(ProductModel.category_id == category_id).first()
    )
    if has_products:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete category: still contains products",
        )

    db.delete(category)
    db.commit()
