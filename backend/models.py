from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Text, JSON, DateTime, Enum as SqlEnum
from sqlalchemy.orm import relationship
import enum
import datetime
from .database import Base
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class DocStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    ARCHIVED = "archived"
    ERROR = "error"

class SegmentStatus(str, enum.Enum):
    NEW = "new"
    TRANSLATED = "translated"
    REVIEWED = "reviewed"
    APPROVED = "approved"

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=generate_uuid)
    filename = Column(String)
    language_source = Column(String, default="fr")
    language_target = Column(String, default="en-GB")
    status = Column(String, default=DocStatus.UPLOADED.value) # Using String for simplicity in SQLite
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    segments = relationship("Segment", back_populates="document")

class Segment(Base):
    __tablename__ = "segments"

    id = Column(String, primary_key=True, default=generate_uuid)
    document_id = Column(String, ForeignKey("documents.id"))
    page_start = Column(Integer, nullable=True)
    page_end = Column(Integer, nullable=True)
    order_index = Column(Integer)
    source_fr_text = Column(Text)
    ocr_confidence_avg = Column(Integer) # Store as 0-100 or float 0-1? Spec says 0-1. Let's use Float or Integer scaled.
    status = Column(String, default=SegmentStatus.NEW.value)

    document = relationship("Document", back_populates="segments")
    translation = relationship("Translation", uselist=False, back_populates="segment")
    review = relationship("Review", uselist=False, back_populates="segment")

class Translation(Base):
    __tablename__ = "translations"

    id = Column(String, primary_key=True, default=generate_uuid)
    segment_id = Column(String, ForeignKey("segments.id"))
    engine = Column(String, default="openai")
    draft_en_text = Column(Text)
    final_en_text = Column(Text, nullable=True)
    glossary_applied = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    segment = relationship("Segment", back_populates="translation")

class Review(Base):
    __tablename__ = "reviews"

    id = Column(String, primary_key=True, default=generate_uuid)
    segment_id = Column(String, ForeignKey("segments.id"))
    engine = Column(String, default="gemini")
    risk = Column(String) # low, medium, high
    issues = Column(JSON) # Array of objects
    suggested_en_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    segment = relationship("Segment", back_populates="review")
