import os
from .celery_app import celery_app
from .database import SessionLocal
from .models import Document, Segment, Translation, Review, DocStatus, SegmentStatus
from .ocr import convert_pdf_to_images, ocr_page, segment_text
from .llm import llm_client
import shutil

@celery_app.task(bind=True)
def process_document_task(self, document_id: str, filepath: str):
    db = SessionLocal()
    try:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            return "Document not found"

        doc.status = DocStatus.PROCESSING
        db.commit()

        # 1. PDF -> Images
        images = convert_pdf_to_images(filepath)

        # 2. OCR & Segment
        all_segments = []
        for page_idx, image in enumerate(images):
            # OCR
            ocr_result = ocr_page(image)
            text = ocr_result["text"]
            confidence = ocr_result["confidence"]

            # Segment
            paragraphs = segment_text(text)

            for i, para in enumerate(paragraphs):
                segment = Segment(
                    document_id=document_id,
                    page_start=page_idx + 1,
                    page_end=page_idx + 1,
                    order_index=len(all_segments) + i,
                    source_fr_text=para,
                    ocr_confidence_avg=int(confidence), # Storing as int for now based on ocr.py
                    status=SegmentStatus.NEW
                )
                db.add(segment)
                db.commit()
                db.refresh(segment)
                all_segments.append(segment)

                # Trigger translation for each segment
                translate_segment_task.delay(segment.id)

        doc.status = DocStatus.READY
        db.commit()
        return f"Processed {len(all_segments)} segments"

    except Exception as e:
        doc.status = DocStatus.ERROR
        db.commit()
        print(f"Error processing document: {e}")
        raise e
    finally:
        db.close()

@celery_app.task
def translate_segment_task(segment_id: str):
    db = SessionLocal()
    try:
        segment = db.query(Segment).filter(Segment.id == segment_id).first()
        if not segment:
            return

        # Call LLM (Mock)
        result = llm_client.translate_segment(segment_id, segment.source_fr_text)

        translation = Translation(
            segment_id=segment.id,
            engine="openai", # or from result
            draft_en_text=result["translation_en"],
            final_en_text=result["translation_en"], # Default final to draft
            glossary_applied=False # Mock
        )

        db.add(translation)
        segment.status = SegmentStatus.TRANSLATED
        db.commit()

        # Trigger review
        review_segment_task.delay(segment.id)

    finally:
        db.close()

@celery_app.task
def review_segment_task(segment_id: str):
    db = SessionLocal()
    try:
        segment = db.query(Segment).filter(Segment.id == segment_id).first()
        translation = db.query(Translation).filter(Translation.segment_id == segment_id).first()

        if not segment or not translation:
            return

        result = llm_client.review_segment(segment_id, segment.source_fr_text, translation.draft_en_text)

        review = Review(
            segment_id=segment.id,
            engine="gemini",
            risk=result["risk"],
            issues=result["issues"],
            suggested_en_text=result["suggested_translation_en"]
        )

        db.add(review)
        segment.status = SegmentStatus.REVIEWED
        db.commit()

    finally:
        db.close()
