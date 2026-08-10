from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app import models
from app.routers import products, orders, categories

app = FastAPI(
    title="Ecommerce Management API",
    description="Hệ thống Quản lý Đơn hàng & Thương mại Điện tử (FastAPI + MySQL + SQLAlchemy)",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

app.include_router(categories.router)
app.include_router(products.router)
app.include_router(orders.router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "error": str(exc.detail),
            "message": str(exc.detail),
            "data": None,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "error": "Validation Error",
            "message": "Dữ liệu đầu vào không hợp lệ",
            "data": exc.errors(),
        },
    )


@app.get("/")
def root():
    return {"message": "Ecommerce Management API is running. See /docs for Swagger UI."}
