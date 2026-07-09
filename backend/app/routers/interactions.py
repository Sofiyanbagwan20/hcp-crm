import datetime as dt
import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.models import Interaction, InteractionEditLog
from app.schemas.schemas import InteractionCreate, InteractionOut, InteractionUpdate

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.get("/", response_model=List[InteractionOut])
def list_interactions(hcp_id: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Interaction)
    if hcp_id:
        q = q.filter(Interaction.hcp_id == hcp_id)
    return q.order_by(Interaction.interaction_date.desc()).all()


@router.get("/{interaction_id}", response_model=InteractionOut)
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(404, "Interaction not found")
    return interaction


@router.post("/", response_model=InteractionOut)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    interaction = Interaction(**payload.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.put("/{interaction_id}", response_model=InteractionOut)
def update_interaction(interaction_id: str, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(404, "Interaction not found")

    updates = payload.model_dump(exclude_unset=True)
    for field, new_value in updates.items():
        old_value = getattr(interaction, field)
        if old_value != new_value:
            db.add(
                InteractionEditLog(
                    interaction_id=interaction.id,
                    edited_field=field,
                    old_value=json.dumps(old_value) if not isinstance(old_value, str) else old_value,
                    new_value=json.dumps(new_value) if not isinstance(new_value, str) else str(new_value),
                )
            )
            setattr(interaction, field, new_value)

    interaction.updated_at = dt.datetime.utcnow()
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("/{interaction_id}/history")
def get_edit_history(interaction_id: str, db: Session = Depends(get_db)):
    logs = (
        db.query(InteractionEditLog)
        .filter(InteractionEditLog.interaction_id == interaction_id)
        .order_by(InteractionEditLog.edited_at.desc())
        .all()
    )
    return [
        {
            "field": log.edited_field,
            "old_value": log.old_value,
            "new_value": log.new_value,
            "edited_at": log.edited_at.isoformat(),
        }
        for log in logs
    ]
