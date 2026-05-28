from datetime import datetime
from typing import List
from bson import ObjectId
import uuid
from app.database.database import Database
from app.schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderUpdateStatus
from fastapi import HTTPException, status
from app.config import settings
import datetime as dt



class OrderService:
    """Handles purchase orders """

    def __init__(self):
        self._collection_name = settings.PURCHASE_ORDER_COLLECTION
        self._vendor_collection_name = settings.VENDOR_COLLECTION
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

    async def create_order(self, payload: PurchaseOrderCreate) -> dict:
        db = Database.get_db()

        # Validate the chosen vendor exists and is active
        vendor = await db[self._vendor_collection_name].find_one({"_id": ObjectId(payload.vendor_id)})
        if not vendor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Selected vendor not found.",
            )
        if not vendor.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected vendor is inactive.",
            )

        built_lines = []
        total = 0.0

        for line in payload.line_items:
            item = await db[self._stock_collection_name].find_one(
                {"_id": ObjectId(line.stock_item_id)}
            )
            if not item:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Stock item '{line.stock_item_id}' not found.",
                )
            if payload.vendor_id not in item.get("approved_vendor_ids", []):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Vendor '{vendor['name']}' is not an approved supplier for item '{item['sku']}'. Link the vendor first."
                )

            line_total = round(line.quantity * item["unit_price"], 2)
            total += line_total
            built_lines.append(
                {
                    "stock_item_id": line.stock_item_id,
                    "sku": item["sku"],
                    "item_name": item["name"],
                    "quantity": line.quantity,
                    "unit_price": item["unit_price"],
                    "line_total": line_total,
                }
            )

        now = datetime.now(dt.timezone.utc)
        order_doc = {
            "order_number": f"PO-{uuid.uuid4()}",
            "vendor_id": payload.vendor_id,
            "vendor_name": vendor["name"],
            "line_items": built_lines,
            "total_amount": round(total, 2),
            "status": "draft",
            "created_at": now,
            "updated_at": now,
        }
        result = await self.collection.insert_one(order_doc)
        order_doc["_id"] = result.inserted_id
        return self._serialize(order_doc)

    async def get_all_orders(self, skip: int = 0, limit: int = 50) -> List[dict]:
        cursor = self.collection.find().skip(skip).limit(limit)
        return [self._serialize(doc) async for doc in cursor]

    async def get_order_by_id(self, order_id: str) -> dict:
        doc = await self.collection.find_one({"_id": ObjectId(order_id)})
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase order not found.",
            )
        return self._serialize(doc)

    async def update_order_status(
        self, order_id: str, payload: PurchaseOrderUpdateStatus
    ) -> dict:
        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(order_id)},
            {"$set": {"status": payload.status.value, "updated_at": datetime.now(dt.timezone.utc)}},
            return_document=True,
        )
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase order not found.",
            )
        return self._serialize(result)

    async def delete_order(self, order_id: str) -> dict:
        result = await self.collection.find_one_and_delete({"_id": ObjectId(order_id)})
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase order not found.",
            )
        return {"detail": f"Purchase order '{result['order_number']}' deleted."}
