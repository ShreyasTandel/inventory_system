from fastapi import APIRouter, Query
from app.services.stock_service import StockService
from app.schemas.stock_item import StockItemCreate, StockItemUpdate, LinkVendorRequest
from app.utils.decorators import handle_internal_errors

router = APIRouter(prefix="/api/v1/stock-items", tags=["Stock Items"])
service = StockService()

@router.post("/", status_code=201)
@handle_internal_errors
async def create_item(payload: StockItemCreate):
    return await service.create_item(payload)

@router.get("/")
@handle_internal_errors
async def list_items(skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200)):
    return await service.get_all_items(skip, limit)

@router.get("/{item_id}")
@handle_internal_errors
async def get_item(item_id: str):
    return await service.get_item_by_id(item_id)

@router.patch("/{item_id}")
@handle_internal_errors
async def update_item(item_id: str, payload: StockItemUpdate):
    return await service.update_item(item_id, payload)

@router.delete("/{item_id}")
@handle_internal_errors
async def delete_item(item_id: str):
    return await service.delete_item(item_id)

@router.post("/{item_id}/vendors")
@handle_internal_errors
async def link_vendor(item_id: str, payload: LinkVendorRequest):
    """Link an approved vendor to this stock item."""
    return await service.link_vendor(item_id, payload.vendor_id)

@router.delete("/{item_id}/vendors/{vendor_id}")
@handle_internal_errors
async def unlink_vendor(item_id: str, vendor_id: str):
    """Remove a vendor from this stock item's approved list"""
    return await service.unlink_vendor(item_id, vendor_id)

@router.get("/{item_id}/vendors")
@handle_internal_errors
async def get_approved_vendors(item_id: str):
    """List all approved vendors for a stock item"""
    return await service.get_approved_vendors(item_id)
