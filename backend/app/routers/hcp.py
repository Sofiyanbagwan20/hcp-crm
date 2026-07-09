from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.models import HCP
from app.schemas.schemas import HCPCreate, HCPOut

router = APIRouter(prefix="/hcps", tags=["hcps"])


@router.get("/", response_model=List[HCPOut])
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).all()


@router.post("/", response_model=HCPOut)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


@router.get("/search")
def search_hcps(q: str, db: Session = Depends(get_db)):
    results = db.query(HCP).filter(HCP.name.ilike(f"%{q}%")).limit(10).all()
    return [{"id": h.id, "name": h.name, "specialty": h.specialty} for h in results]
