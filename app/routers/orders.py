from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import OrderCreate
from app.schemas.response import APIResponse
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=APIResponse, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    order = order_service.create_order(db, payload)
    response = order_service.build_order_response(order)
    return APIResponse(
        statusCode=201, error=None, message="Order created", data=response.model_dump()
    )


@router.get("/{id}", response_model=APIResponse)
def get_order(id: int, db: Session = Depends(get_db)):
    order = order_service.get_order_detail(db, id)
    response = order_service.build_order_response(order)
    return APIResponse(statusCode=200, error=None, message="Success", data=response.model_dump())
