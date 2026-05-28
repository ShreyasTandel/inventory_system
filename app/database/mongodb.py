from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from app.config import settings
from app.database.base import BaseDatabase

class MongoDatabase(BaseDatabase):
    """Singleton-style async MongoDB connection manager."""
    _client: Optional[AsyncIOMotorClient] = None
    _Collection_idx_map = {
        settings.STOCK_COLLECTION: [
            {"keys": "sku", "unique": True},
        ],
        settings.VENDOR_COLLECTION: [
            {"keys": "vendor_code", "unique": True},
        ],
        settings.PURCHASE_ORDER_COLLECTION: [
            {"keys": "order_number", "unique": True},
        ],
    }
   
    @classmethod
    async def connect(cls) -> None:
        uri = settings.MONGO_URI
        cls._client = AsyncIOMotorClient(uri)
        db = cls._client[settings.DATABASE_NAME]

        ## This is to avoid any duplicate resources to be created during the concurrent requests
        await db[settings.STOCK_COLLECTION].create_index("sku", unique=True)
        await db[settings.VENDOR_COLLECTION].create_index("vendor_code", unique=True)
        await db[settings.PURCHASE_ORDER_COLLECTION].create_index("order_number", unique=True)

        # Auto-provision collections and indexes
        await cls._provision_collections(db)

    @classmethod
    async def _provision_collections(cls, db) -> None:
        """
        Ensure all required collections and indexes exist.
        """
        existing_collections = await db.list_collection_names()
        for collection_name, indexes in cls._Collection_idx_map.items():
            # Explicitly create collection if it doesn't exist
            if collection_name not in existing_collections:
                await db.create_collection(collection_name)
                print(f"Created collection: '{collection_name}'")
            else:
                print(f"Collection already exists: '{collection_name}'")
            # Ensure all required indexes
            collection = db[collection_name]
            for index_def in indexes:
                keys = index_def["keys"]
                unique = index_def.get("unique", False)
                try:
                    await collection.create_index(keys, unique=unique)
                except Exception as e:
                    raise

    @classmethod
    async def disconnect(cls) -> None:
        if cls._client:
            cls._client.close()
            cls._client = None

    @classmethod
    def get_db(cls):
        if cls._client is None:
            raise RuntimeError("Database not connected. Call Database.connect() first.")
        return cls._client[settings.DATABASE_NAME]
