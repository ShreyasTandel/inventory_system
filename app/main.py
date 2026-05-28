from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database.database import Database
from app.routes import stock_routes, vendor_routes, order_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    await Database.connect()
    yield
    await Database.disconnect()


app = FastAPI(
    title="Multi-Vendor Inventory System",
    description="Stock management with many-to-many vendor relations and purchase ordering.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(stock_routes.router)
app.include_router(vendor_routes.router)
app.include_router(order_routes.router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}
