from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.controllers import customer_controller, delivery_zone_controller, order_controller
from app.services.exceptions import BusinessRuleError, ConflictError, NotFoundError

app = FastAPI(
    title="API обработки заказов ТСК «Дачник»",
    description=(
        "REST API и слой бизнес-логики для системы обработки интернет-заказов "
        "по зонам доставки ТСК «Дачник» (ЛР №5 по дисциплине КПиР)."
    ),
    version="1.0.0",
)

app.include_router(customer_controller.router)
app.include_router(delivery_zone_controller.router)
app.include_router(order_controller.router)


@app.get("/", tags=["health"], summary="Проверка доступности сервиса")
def root():
    return {
        "service": "dachnik-delivery-api",
        "status": "ok",
        "docs": "/docs",
    }


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.detail},
    )


@app.exception_handler(ConflictError)
async def conflict_handler(request: Request, exc: ConflictError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.detail},
    )


@app.exception_handler(BusinessRuleError)
async def business_rule_handler(request: Request, exc: BusinessRuleError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.detail},
    )
