from datetime import datetime
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Complaint
from .schemas import AnalyseRequest, ComplaintCreate, ComplaintOut
from .workflow import analyse

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AIVOA Complaint Copilot API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health(): return {"status": "ok"}

@app.post("/api/analyse")
def analyse_complaint(payload: AnalyseRequest): return analyse(payload.content)

@app.get("/api/complaints", response_model=list[ComplaintOut])
def list_complaints(db: Session = Depends(get_db)):
    return db.query(Complaint).order_by(Complaint.created_at.desc()).all()

@app.post("/api/complaints", response_model=ComplaintOut)
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db)):
    complaint = Complaint(**payload.model_dump(), complaint_number=f"CC-{datetime.utcnow():%Y%m%d}-{db.query(Complaint).count()+1:03d}")
    db.add(complaint); db.commit(); db.refresh(complaint)
    return complaint
