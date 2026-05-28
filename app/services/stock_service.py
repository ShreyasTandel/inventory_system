from datetime import datetime
from typing import List
from bson import ObjectId
from app.database.database import Database
from app.schemas.stock_item import StockItemCreate, StockItemUpdate
from fastapi import HTTPException, status
from app.config import settings
import datetime as dt


class StockService:
    """Handles all business logic for stock items."""

    def __init__(self):
        self._collection_name = settings.STOCK_COLLECTION
        self._vendor_collection_name = settings.VENDOR_COLLECTION

    @property
    def collection(self):
        return Database.get_db()[self._collection_name]

    @staticmethod
    def _serialize(doc: dict) -> dict:
        doc["id"] = str(doc.pop("_id"))
        doc["created_at"] = doc["created_at"].isoformat()
        doc["updated_at"] = doc["updated_at"].isoformat()
        return doc

    async def create_item(self, payload: StockItemCreate) -> dict:
        """ Method to create new item
        """
        item_exists = await self.collection.find_one({"sku": payload.sku})
        if item_exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Stock item with SKU '{payload.sku}' already exists.",
            )
        now = datetime.now(dt.timezone.utc)
        doc = {
            **payload.model_dump(),
            "approved_vendor_ids": [],
            "created_at": now,
            "updated_at": now,
        }
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return self._serialize(doc)

    async def get_all_items(self, skip: int = 0, limit: int = 50) -> List[dict]:
        """ Method to list all items
            skip and limit is added to help in pagination, there could be multiple items, we can't load all of them together.
        """
        cursor = self.collection.find().skip(skip).limit(limit)  
        return [self._serialize(doc) async for doc in cursor]

    async def get_item_by_id(self, item_id: str) -> dict:
        """ Method to get an item
        """
        doc = await self.collection.find_one({"_id": ObjectId(item_id)})
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found."
            )
        return self._serialize(doc)

    async def update_item(self, item_id: str, payload: StockItemUpdate) -> dict:
        """ Method to update item details
        """
        updates = {k: v for k, v in payload.model_dump().items() if v is not None}
        if not updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update.",
            )
        updates["updated_at"] = datetime.now(dt.timezone.utc)
        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(item_id)},
            {"$set": updates},
            return_document=True,
        )
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found."
            )
        return self._serialize(result)

    async def delete_item(self, item_id: str) -> dict:
        """ Mthod to delete the item from inventory
        """
        result = await self.collection.find_one_and_delete({"_id": ObjectId(item_id)})
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found."
            )
        return {"detail": f"Stock item '{result['sku']}' deleted."}

    async def link_vendor(self, item_id: str, vendor_id: str) -> dict:
        """Add a vendor to the stock item's approved vendor list."""

        vendor = await Database.get_db()[self._vendor_collection_name].find_one(
            {"_id": ObjectId(vendor_id)}
        )
        if not vendor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found."
            )

        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(item_id)},
            {
                "$addToSet": {"approved_vendor_ids": vendor_id},
                "$set": {"updated_at": datetime.now(dt.timezone.utc)},
            },
            return_document=True,
        )
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found."
            )
        return self._serialize(result)

    async def unlink_vendor(self, item_id: str, vendor_id: str) -> dict:
        """Remove a vendor from the stock item's approved vendor list."""
        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(item_id)},
            {
                "$pull": {"approved_vendor_ids": vendor_id},
                "$set": {"updated_at": datetime.now(dt.timezone.utc)},
            },
            return_document=True,
        )
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found."
            )
        return self._serialize(result)

    async def get_approved_vendors(self, item_id: str) -> List[dict]:
        """Return all vendors approved for a given stock item."""
        item = await self.collection.find_one({"_id": ObjectId(item_id)})
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found."
            )
        vendor_oids = [ObjectId(vid) for vid in item.get("approved_vendor_ids", [])]
        if not vendor_oids:
            return []

        cursor = Database.get_db()[self._vendor_collection_name].find({"_id": {"$in": vendor_oids}})
        vendors = []
        async for vendor in cursor:
            vendor["id"] = str(vendor.pop("_id"))
            vendor["created_at"] = vendor["created_at"].isoformat()
            vendor["updated_at"] = vendor["updated_at"].isoformat()
            vendors.append(vendor)
        return vendors
