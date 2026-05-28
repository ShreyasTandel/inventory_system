from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URI: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "inventory_system"
    STOCK_COLLECTION: str = "stock_items"
    VENDOR_COLLECTION: str = "vendors"
    PURCHASE_ORDER_COLLECTION: str = "purchase_orders"

settings = Settings()
