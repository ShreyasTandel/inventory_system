from pydantic import BaseModel, Field
from typing import List, Optional
from app.models.purchase_order import OrderStatus


class OrderLineItemCreate(BaseModel):
    stock_item_id: str
    quantity: int = Field(..., gt=0)


class PurchaseOrderCreate(BaseModel):
    vendor_id: str
    line_items: List[OrderLineItemCreate] = Field(..., min_length=1)


class PurchaseOrderUpdateStatus(BaseModel):
    status: OrderStatus


class PurchaseOrderResponse(BaseModel):
    id: str
    order_number: str
    vendor_id: str
    vendor_name: str
    line_items: list
    total_amount: float
    status: str
    created_at: str
    updated_at: str
