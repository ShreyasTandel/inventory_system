from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import datetime as dt


class Vendor(BaseModel):
    """Represents a supplier/vendor in the system."""

    id: Optional[str] = Field(None, alias="_id")
    vendor_code: str = Field(..., description="Unique vendor identifier code")
    name: str
    contact_person: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(dt.timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(dt.timezone.utc))
    class Config:
        populate_by_name = True


# if __name__ == "__main__":
    # for testing
    # obj = Vendor(
    #     _id = "1",
    #     vendor_code="2",
    #     name="vendor1"
    # )
    # print(obj.created_at)