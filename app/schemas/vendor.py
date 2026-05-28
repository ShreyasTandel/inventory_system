from pydantic import BaseModel, Field
from typing import Optional


class VendorCreate(BaseModel):
    vendor_code: str
    name: str
    contact_person: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""


class VendorUpdate(BaseModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None


class VendorResponse(BaseModel):
    id: str
    vendor_code: str
    name: str
    contact_person: str
    email: str
    phone: str
    address: str
    is_active: bool
    created_at: str
    updated_at: str
