from fastapi import APIRouter, Query
from app.services.vendor_service import VendorService
from app.schemas.vendor import VendorCreate, VendorUpdate
from app.utils.decorators import handle_internal_errors

router = APIRouter(prefix="/api/v1/vendors", tags=["Vendors"])
service = VendorService()

@router.post("/", status_code=201)
@handle_internal_errors
async def create_vendor(payload: VendorCreate):
    return await service.create_vendor(payload)

@router.get("/")
@handle_internal_errors
async def list_vendors(skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200)):
    return await service.get_all_vendors(skip, limit)

@router.get("/{vendor_id}")
@handle_internal_errors
async def get_vendor(vendor_id: str):
    return await service.get_vendor_by_id(vendor_id)

@router.patch("/{vendor_id}")
@handle_internal_errors
async def update_vendor(vendor_id: str, payload: VendorUpdate):
    return await service.update_vendor(vendor_id, payload)

@router.delete("/{vendor_id}")
@handle_internal_errors
async def delete_vendor(vendor_id: str):
    return await service.delete_vendor(vendor_id)
