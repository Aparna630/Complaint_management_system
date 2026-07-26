from datetime import datetime
from pydantic import BaseModel, Field

class AnalyseRequest(BaseModel):
    content: str = Field(min_length=10)

class ComplaintCreate(BaseModel):
    product_name: str
    batch_number: str = ""
    market: str = ""
    category: str = "Other"
    description: str
    reporter_name: str = ""
    patient_impact: str = "Unknown"
    risk_level: str = "Pending"
    ai_summary: str = ""

class ComplaintOut(ComplaintCreate):
    id: int
    complaint_number: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True
