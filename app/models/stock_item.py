from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import datetime as dt


class StockItem(BaseModel):
    """Represents a unique item in the central stock registry."""

    id: Optional[str] = Field(None, alias="_id")
    sku: str       # Stock Keeping Unit. (Referred from internet)
    name: str
    description: str = ""
    category: str = ""
    unit_price: float = Field(..., ge=0)
    quantity_on_hand: int = Field(default=0, ge=0)
    approved_vendor_ids: List[str] = Field(
        default_factory=list,
        description="List of vendor IDs approved to supply this item (many-to-many link)",
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(dt.timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(dt.timezone.utc))

    class Config:
        populate_by_name = True
