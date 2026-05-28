from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
import datetime as dt


class OrderStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class OrderLineItem(BaseModel):
    """A single line in a purchase order."""

    stock_item_id: str
    sku: str
    item_name: str
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., ge=0)
    line_total: float = 0.0


class PurchaseOrder(BaseModel):
    """A purchase order placed with a specific vendor for one or more stock items."""
    id: Optional[str] = Field(None, alias="_id")
    order_number: str = Field(..., description="Auto-generated or user-provided PO number")
    vendor_id: str = Field(..., description="The chosen vendor for this order")
    vendor_name: str = ""
    line_items: List[OrderLineItem] = Field(default_factory=list)
    total_amount: float = 0.0
    status: OrderStatus = OrderStatus.DRAFT
    created_at: datetime = Field(default_factory=lambda: datetime.now(dt.timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(dt.timezone.utc))

    class Config:
        populate_by_name = True
