import os
import requests
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API Gateway")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://order-service:8000")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8001")

@app.get("/health")
def health():
    return {"status": "ok", "service": "gateway"}

# Order Routes

@app.post("/api/orders")
async def create_order(request: Request):
    body = await request.json()
    response = requests.post(f"{ORDER_SERVICE_URL}/orders", json=body)
    return JSONResponse(content=response.json(), status_code=response.status_code)

@app.get("/api/orders")
def list_orders():
    response = requests.get(f"{ORDER_SERVICE_URL}/orders")
    return JSONResponse(content=response.json(), status_code=response.status_code)

@app.get("/api/orders/{order_id}")
def get_order(order_id: int):
    response = requests.get(f"{ORDER_SERVICE_URL}/orders/{order_id}")
    return JSONResponse(content=response.json(), status_code=response.status_code)

@app.put("/api/orders/{order_id}")
async def update_order(order_id: int, request: Request):
    body = await request.json()
    response = requests.put(f"{ORDER_SERVICE_URL}/orders/{order_id}", json=body)
    return JSONResponse(content=response.json(), status_code=response.status_code)

@app.delete("/api/orders/{order_id}")
def delete_order(order_id: int):
    response = requests.delete(f"{ORDER_SERVICE_URL}/orders/{order_id}")
    return JSONResponse(status_code=response.status_code, content={})

# Notification Routes

@app.get("/api/notifications")
def list_notifications():
    response = requests.get(f"{NOTIFICATION_SERVICE_URL}/notifications")
    return JSONResponse(content=response.json(), status_code=response.status_code)

@app.get("/api/notifications/{notification_id}")
def get_notification(notification_id: int):
    response = requests.get(f"{NOTIFICATION_SERVICE_URL}/notifications/{notification_id}")
    return JSONResponse(content=response.json(), status_code=response.status_code)
