from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryResponse
from app.schemas.response import APIResponse
from app.services import category_service
from app.models.category import CategoryModel

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("/", response_model=APIResponse, status_code=201)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    category = CategoryModel(name=payload.name, description=payload.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    data = CategoryResponse.model_validate(category).model_dump()
    return APIResponse(statusCode=201, error=None, message="Category created", data=data)


@router.delete("/{id}", response_model=APIResponse)
def delete_category(id: int, db: Session = Depends(get_db)):
    category_service.delete_category(db, id)
    return APIResponse(statusCode=200, error=None, message="Category deleted", data=None)
