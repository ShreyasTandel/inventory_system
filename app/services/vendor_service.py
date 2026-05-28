from datetime import datetime
from typing import List
from bson import ObjectId
from app.database.database import Database
from app.schemas.vendor import VendorCreate, VendorUpdate
from fastapi import HTTPException, status
from app.config import settings
import datetime as dt


class VendorService:
    """Handles all business logic for vendor management."""

    def __init__(self):
        self._collection_name = settings.VENDOR_COLLECTION
        self._stock_collection_name = settings.STOCK_COLLECTION

    @property
    def collection(self):
        return Database.get_db()[self._collection_name]

    @staticmethod
    def _serialize(doc: dict) -> dict:
        doc["id"] = str(doc.pop("_id"))
        doc["created_at"] = doc["created_at"].isoformat()
        doc["updated_at"] = doc["updated_at"].isoformat()
        return doc

    async def create_vendor(self, payload: VendorCreate) -> dict:
        vendor_exists = await self.collection.find_one({"vendor_code": payload.vendor_code})
        if vendor_exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Vendor with code '{payload.vendor_code}' already exists.",
            )
        now = datetime.now(dt.timezone.utc)
        doc = {**payload.model_dump(), 
               "is_active": True, 
               "created_at": now, 
               "updated_at": now}
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return self._serialize(doc)

    async def get_all_vendors(self, skip: int = 0, limit: int = 50) -> List[dict]:
        cursor = self.collection.find().skip(skip).limit(limit)
        return [self._serialize(doc) async for doc in cursor]

    async def get_vendor_by_id(self, vendor_id: str) -> dict:
        doc = await self.collection.find_one({"_id": ObjectId(vendor_id)})
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found."
            )
        return self._serialize(doc)

    async def update_vendor(self, vendor_id: str, payload: VendorUpdate) -> dict:
        updates = {k: v for k, v in payload.model_dump().items() if v is not None}
        if not updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update."
            )
        updates["updated_at"] = datetime.now(dt.timezone.utc)
        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(vendor_id)},
            {"$set": updates},
            return_document=True,
        )
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found"
            )
        return self._serialize(result)

    async def delete_vendor(self, vendor_id: str) -> dict:
        result = await self.collection.find_one_and_delete({"_id": ObjectId(vendor_id)})
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found."
            )
        # Also clean up references in stock items
        await Database.get_db()[self._stock_collection_name].update_many(
            {"approved_vendor_ids": vendor_id},
            {"$pull": {"approved_vendor_ids": vendor_id}},
        )
        return {"detail": f"Vendor '{result['vendor_code']}' deleted and unlinked from all items."}
