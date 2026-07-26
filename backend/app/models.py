from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Text
from .database import Base

class Complaint(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True)
    complaint_number = Column(String(40), unique=True, index=True)
    product_name = Column(String(200), default="")
    batch_number = Column(String(100), default="")
    market = Column(String(100), default="")
    category = Column(String(100), default="")
    description = Column(Text, default="")
    reporter_name = Column(String(200), default="")
    patient_impact = Column(String(100), default="Unknown")
    status = Column(String(50), default="Open")
    risk_level = Column(String(50), default="Pending")
    ai_summary = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
