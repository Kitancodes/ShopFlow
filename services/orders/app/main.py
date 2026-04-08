import os
import requests
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from .database import engine, get_db, Base
from . import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Order Service")

NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8001")

# Pydantic schemas
class OrderCreate(BaseModel):
    item: str
    quantity: int

class OrderUpdate(BaseModel):
    status: str

# Helper function to notify notification service
def notify(order_id: int, item: str, status: str):
    try:
        requests.post(f"{NOTIFICATION_SERVICE_URL}/notifications", json={
            "order_id": order_id,
            "item": item,
            "status": status
        })
    except Exception:
        pass

# Routes
@app.get("/health")
def health():
    return {"status": "ok", "service": "orders"}

@app.post("/orders", status_code=201)
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    new_order = models.Order(
        item=order.item,
        quantity=order.quantity,
        status="pending"
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    notify(new_order.id, new_order.item, new_order.status)
    return new_order

@app.get("/orders")
def list_orders(db: Session = Depends(get_db)):
    return db.query(models.Order).all()

@app.get("/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.put("/orders/{order_id}")
def update_order(order_id: int, update: OrderUpdate, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = update.status
    db.commit()
    db.refresh(order)
    notify(order.id, order.item, order.status)
    return order

@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(order)
    db.commit()
    return None

