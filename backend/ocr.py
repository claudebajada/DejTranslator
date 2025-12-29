import pytesseract
from pdf2image import convert_from_path
from typing import List, Dict, Any
import os

def convert_pdf_to_images(pdf_path: str) -> List[Any]:
    """Converts a PDF to a list of PIL Images."""
    return convert_from_path(pdf_path)

def ocr_page(image: Any) -> Dict[str, Any]:
    """
    Runs OCR on a single page image.
    Returns a dictionary with:
    - text: str (raw text)
    - confidence: float (average confidence)
    """
    # Get detailed data including confidence
    data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

    text_parts = []
    confidences = []

    n_boxes = len(data['text'])
    for i in range(n_boxes):
        if int(data['conf'][i]) > -1: # -1 means no text/background
            text = data['text'][i].strip()
            if text:
                text_parts.append(text)
                confidences.append(float(data['conf'][i]))

    full_text = pytesseract.image_to_string(image)
    avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

    return {
        "text": full_text,
        "confidence": avg_conf
    }

def segment_text(text: str) -> List[str]:
    """
    Simple heuristic to split text into paragraphs.
    Splits by double newlines.
    """
    # Normalize newlines
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    # Split by double newlines to find paragraphs
    paragraphs = [p.strip() for p in normalized.split('\n\n') if p.strip()]
    return paragraphs
