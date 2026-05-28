# Multi-Vendor Inventory Management System

# Tech Stack
* Python 3.11+
* FastAPI
* MongoDB

# Installation & Setup

## 1. Extract the Zip and then go inside the inventory_system folder
cd inventory_system

## 2. Create Virtual Environment
python3 -m venv venv
source venv/bin/activate

## 3. Install Dependencies
pip3 install -r requirements.txt

## 4. Run application
uvicorn app.main:app --reload --port 8000

Application will run at: http://localhost:8000
Swagger UI: http://localhost:8000/docs

# API Endpoints
Base URL: http://localhost:8000/api/v1
Health Check : 
    - GET `/health` - Returns application health status.

### Response
{
  "status": "ok"
}


# Purchase Order Workflow

## Step 1 — Create Vendors
POST /api/v1/vendors/

## Step 2 — Create Stock Items
POST /api/v1/stock-items/

## Step 3 — Link Approved Vendors
POST /api/v1/stock-items/{item_id}/vendors

## Step 4 — Create Purchase Order
POST /api/v1/purchase-orders/


# Features

## Stock Item Management
* Create stock items
* Update stock items
* Delete stock items

## Vendor Management
* Create vendors
* Update vendors
* Delete vendors
* Link approved vendors to stock items
* Remove vendor approvals
* Retrieve approved vendors for a stock item

## Purchase Order Management
* Create purchase orders

## Additional Features
* Async database operations
* Centralized exception handling
* Pagination support
