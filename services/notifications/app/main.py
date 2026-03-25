from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import engine, get_db, Base
from models import Notification

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Notification Service")

class NotificationCreate(BaseModel):
    order_id: int
    item: str
    status: str

@app.get("/health")
def health():
    return {"status": "ok", "service": "notifications"}

@app.post("/notifications", status_code=201)
def create_notification(payload: NotificationCreate, db: Session = Depends(get_db)):
    notification = Notification(
        order_id=payload.order_id,
        item=payload.item,
        status=payload.status
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification

@app.get("/notifications")
def list_notifications(db: Session = Depends(get_db)):
    return db.query(Notification).all()

@app.get("/notifications/{notification_id}")
def get_notification(notification_id: int, db: Session = Depends(get_db)):
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification
