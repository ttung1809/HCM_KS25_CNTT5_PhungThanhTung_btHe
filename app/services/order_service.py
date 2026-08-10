import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.order import OrderModel
from app.models.order_item import OrderItemModel
from app.models.product import ProductModel
from app.schemas.order import OrderCreate, OrderResponse, OrderItemResponse


def _generate_order_code() -> str:
    return f"ORD{uuid.uuid4().hex[:8].upper()}"


def create_order(db: Session, payload: OrderCreate) -> OrderModel:
    try:
        product_map: dict[int, ProductModel] = {}
        for item in payload.items:
            product = (
                db.query(ProductModel)
                .filter(ProductModel.id == item.product_id)
                .first()
            )
            if not product:
                raise HTTPException(
                    status_code=400,
                    detail=f"Product id={item.product_id} not found",
                )
            if product.stock_quantity < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Out of Stock: product '{product.name}' "
                        f"only has {product.stock_quantity} left, "
                        f"requested {item.quantity}"
                    ),
                )
            product_map[item.product_id] = product

        order = OrderModel(
            order_code=_generate_order_code(),
            customer_name=payload.customer_name,
            total_amount=0.0,
            status="COMPLETED",
        )
        db.add(order)
        db.flush()

        total_amount = 0.0
        for item in payload.items:
            product = product_map[item.product_id]
            unit_price = product.price
            line_total = unit_price * item.quantity
            total_amount += line_total

            order_item = OrderItemModel(
                order_id=order.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=unit_price,
            )
            db.add(order_item)

            product.stock_quantity -= item.quantity

        order.total_amount = total_amount

        db.commit()
        db.refresh(order)
        return order

    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Order failed: {exc}") from exc


def get_order_detail(db: Session, order_id: int) -> OrderModel:
    order = (
        db.query(OrderModel)
        .options(
            joinedload(OrderModel.items).joinedload(OrderItemModel.product)
        )
        .filter(OrderModel.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Not Found")

    return order


def build_order_response(order: OrderModel) -> OrderResponse:
    items = [
        OrderItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name if item.product else "",
            quantity=item.quantity,
            unit_price=item.unit_price,
        )
        for item in order.items
    ]
    return OrderResponse(
        id=order.id,
        order_code=order.order_code,
        customer_name=order.customer_name,
        total_amount=order.total_amount,
        status=order.status,
        created_at=order.created_at,
        items=items,
    )
