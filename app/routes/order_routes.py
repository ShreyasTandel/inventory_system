from fastapi import APIRouter, Query
from app.services.order_service import OrderService
from app.schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderUpdateStatus
from app.utils.decorators import handle_internal_errors

router = APIRouter(prefix="/api/v1/purchase-orders", tags=["Purchase Orders"])
service = OrderService()

@router.post("/", status_code=201)
@handle_internal_errors
async def create_order(payload: PurchaseOrderCreate):
    return await service.create_order(payload)

@router.get("/")
@handle_internal_errors
async def list_orders(skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200)):
    return await service.get_all_orders(skip, limit)

@router.get("/{order_id}")
@handle_internal_errors
async def get_order(order_id: str):
    return await service.get_order_by_id(order_id)

@router.patch("/{order_id}/status")
@handle_internal_errors
async def update_order_status(order_id: str, payload: PurchaseOrderUpdateStatus):
    return await service.update_order_status(order_id, payload)

@router.delete("/{order_id}")
@handle_internal_errors
async def delete_order(order_id: str):
    return await service.delete_order(order_id)
