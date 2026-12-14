from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    auth,
    brands,
    cars,
    cart,
    catalog,
    customer,
    health,
    orders,
    payments,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(brands.router)
api_router.include_router(cars.router)
api_router.include_router(catalog.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(payments.router)
api_router.include_router(customer.router)
api_router.include_router(admin.router)
