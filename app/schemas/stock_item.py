from pydantic import BaseModel, Field
from typing import Optional, List


class StockItemCreate(BaseModel):
    sku: str          # stock keeping unit (unique identifier)
    name: str
    description: str = ""
    category: str = ""
    unit_price: float = Field(..., ge=0)
    quantity_on_hand: int = Field(default=0, ge=0)


class StockItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = Field(None, ge=0)
    quantity_on_hand: Optional[int] = Field(None, ge=0)


class LinkVendorRequest(BaseModel):
    """Request body to link or unlink a vendor to a stock item."""
    vendor_id: str


class StockItemResponse(BaseModel):
    id: str
    sku: str
    name: str
    description: str
    category: str
    unit_price: float
    quantity_on_hand: int
    approved_vendor_ids: List[str]
    created_at: str
    updated_at: str
