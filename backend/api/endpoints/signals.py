from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from models import models
from schemas import schemas

router = APIRouter()

@router.get("/", response_model=List[schemas.Signal])
def get_signals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    signals = db.query(models.Signal).order_by(models.Signal.created_at.desc()).offset(skip).limit(limit).all()
    return signals

@router.post("/", response_model=schemas.Signal)
def create_signal(signal: schemas.SignalCreate, db: Session = Depends(get_db)):
    db_signal = models.Signal(**signal.dict())
    db.add(db_signal)
    db.commit()
    db.refresh(db_signal)
    return db_signal
