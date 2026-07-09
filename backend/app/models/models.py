import uuid
import datetime as dt

from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Text,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from app.db import Base


def gen_uuid():
    return str(uuid.uuid4())


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(150), nullable=False)
    specialty = Column(String(150))
    hospital = Column(String(200))
    email = Column(String(150))
    phone = Column(String(50))
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Rep(Base):
    __tablename__ = "reps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(150), nullable=False)
    territory = Column(String(150))
    email = Column(String(150))


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=False)
    rep_id = Column(String(36), ForeignKey("reps.id"), nullable=True)

    interaction_type = Column(String(50))  # visit / call / email / conference
    interaction_date = Column(DateTime, default=dt.datetime.utcnow)

    products_discussed = Column(JSON, default=list)   # ["DrugA", "DrugB"]
    key_points = Column(Text)                          # summarized discussion
    sentiment = Column(String(20))                     # positive/neutral/negative
    samples_given = Column(Integer, default=0)
    follow_up_action = Column(Text)
    follow_up_date = Column(DateTime, nullable=True)

    source = Column(String(20), default="form")        # form / chat
    raw_input = Column(Text, nullable=True)             # original free text (chat mode)

    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
    edit_logs = relationship("InteractionEditLog", back_populates="interaction")


class InteractionEditLog(Base):
    __tablename__ = "interaction_edit_log"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    interaction_id = Column(String(36), ForeignKey("interactions.id"), nullable=False)
    edited_field = Column(String(100))
    old_value = Column(Text)
    new_value = Column(Text)
    edited_at = Column(DateTime, default=dt.datetime.utcnow)

    interaction = relationship("Interaction", back_populates="edit_logs")


class FollowUpTask(Base):
    __tablename__ = "follow_up_tasks"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    interaction_id = Column(String(36), ForeignKey("interactions.id"), nullable=True)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=True)
    description = Column(Text)
    due_date = Column(DateTime, nullable=True)
    status = Column(String(20), default="pending")  # pending / done
    created_at = Column(DateTime, default=dt.datetime.utcnow)
