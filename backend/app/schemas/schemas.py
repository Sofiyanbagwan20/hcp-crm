import datetime as dt
from typing import List, Optional

from pydantic import BaseModel


class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPOut(HCPBase):
    id: str

    class Config:
        from_attributes = True


class InteractionBase(BaseModel):
    hcp_id: str
    rep_id: Optional[str] = None
    interaction_type: str
    interaction_date: Optional[dt.datetime] = None
    products_discussed: List[str] = []
    key_points: Optional[str] = None
    sentiment: Optional[str] = "neutral"
    samples_given: Optional[int] = 0
    follow_up_action: Optional[str] = None
    follow_up_date: Optional[dt.datetime] = None
    source: Optional[str] = "form"
    raw_input: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    interaction_type: Optional[str] = None
    products_discussed: Optional[List[str]] = None
    key_points: Optional[str] = None
    sentiment: Optional[str] = None
    samples_given: Optional[int] = None
    follow_up_action: Optional[str] = None
    follow_up_date: Optional[dt.datetime] = None


class InteractionOut(InteractionBase):
    id: str
    created_at: dt.datetime
    updated_at: dt.datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    session_id: str
    message: str
    rep_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    tool_used: Optional[str] = None
    data: Optional[dict] = None
