from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import shutil
import os
import uuid

from .database import engine, Base, get_db
from .models import Document, Segment, Translation, Review, DocStatus
from .tasks import process_document_task
from pydantic import BaseModel

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Pydantic Models for Response
class SegmentResponse(BaseModel):
    id: str
    source_fr_text: str
    status: str
    ocr_confidence_avg: int
    draft_en_text: str | None = None
    final_en_text: str | None = None
    review_issues: list | None = None
    review_risk: str | None = None

class DocumentResponse(BaseModel):
    id: str
    filename: str
    status: str
    created_at: str

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_id = str(uuid.uuid4())
    filename = f"{file_id}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db_doc = Document(id=file_id, filename=file.filename, status=DocStatus.UPLOADED.value)
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)

    # Trigger processing
    process_document_task.delay(db_doc.id, filepath)

    return {"id": db_doc.id, "status": "uploaded"}

@app.get("/documents", response_model=List[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [{"id": d.id, "filename": d.filename, "status": d.status, "created_at": str(d.created_at)} for d in docs]

@app.get("/documents/{doc_id}")
def get_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"id": doc.id, "filename": doc.filename, "status": doc.status}

@app.get("/documents/{doc_id}/segments", response_model=List[SegmentResponse])
def get_segments(doc_id: str, db: Session = Depends(get_db)):
    segments = db.query(Segment).filter(Segment.document_id == doc_id).order_by(Segment.order_index).all()

    results = []
    for s in segments:
        trans = s.translation
        rev = s.review

        results.append(SegmentResponse(
            id=s.id,
            source_fr_text=s.source_fr_text,
            status=s.status,
            ocr_confidence_avg=s.ocr_confidence_avg,
            draft_en_text=trans.draft_en_text if trans else None,
            final_en_text=trans.final_en_text if trans else None,
            review_issues=rev.issues if rev else [],
            review_risk=rev.risk if rev else None
        ))
    return results

class TranslationUpdate(BaseModel):
    final_en_text: str

@app.patch("/segments/{segment_id}/translation")
def update_translation(segment_id: str, update: TranslationUpdate, db: Session = Depends(get_db)):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(404, "Segment not found")

    if not segment.translation:
        raise HTTPException(400, "Translation not found for segment")

    segment.translation.final_en_text = update.final_en_text
    db.commit()
    return {"status": "updated"}

@app.post("/segments/{segment_id}/approve")
def approve_segment(segment_id: str, db: Session = Depends(get_db)):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(404, "Segment not found")

    segment.status = "approved"
    db.commit()
    return {"status": "approved"}
