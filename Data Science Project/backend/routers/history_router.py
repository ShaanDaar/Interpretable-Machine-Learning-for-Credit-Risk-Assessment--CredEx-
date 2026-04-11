"""
history_router.py
-----------------
POST /api/history/save
GET /api/history
GET /api/history/{id}
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Any
import json

from backend.database import get_db, History
from backend.auth import get_current_user

router = APIRouter()

class SaveHistoryRequest(BaseModel):
    features: dict[str, Any]
    prediction: dict[str, Any]
    explanation: dict[str, Any]

@router.post("/save")
def save_history(request: SaveHistoryRequest, user = Depends(get_current_user), db: Session = Depends(get_db)):
    record = History(
        user_id=user.id,
        features_json=json.dumps(request.features),
        prediction_json=json.dumps(request.prediction),
        explanation_json=json.dumps(request.explanation),
        document_names=json.dumps([]) # Optional, storing empty list for now
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"id": record.id}

@router.get("")
def get_all_history(user = Depends(get_current_user), db: Session = Depends(get_db)):
    records = db.query(History).filter(History.user_id == user.id).order_by(History.created_at.desc()).all()
    out = []
    for r in records:
        pred = json.loads(r.prediction_json)
        expl = json.loads(r.explanation_json)
        out.append({
            "id": r.id,
            "created_at": r.created_at,
            "prediction": pred,
            "explanation": expl,
            "summary": expl.get("summary", {})
        })
    return {"history": out}

@router.get("/{id}")
def get_history(id: int, user = Depends(get_current_user), db: Session = Depends(get_db)):
    record = db.query(History).filter(History.id == id, History.user_id == user.id).first()
    if not record:
        raise HTTPException(status_code=403, detail="Not authorized or not found")
        
    return {
        "id": record.id,
        "created_at": record.created_at,
        "features": json.loads(record.features_json),
        "prediction": json.loads(record.prediction_json),
        "explanation": json.loads(record.explanation_json)
    }
