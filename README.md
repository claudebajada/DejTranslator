# Translation Pipeline MVP

A "vertical slice" implementation of a translation pipeline using PDF ingestion, OCR, LLM Translation (ChatGPT), and Independent Review (Gemini).

## Project Structure

- `backend/`: FastAPI application with Celery worker for processing.
- `frontend/`: Next.js application for document management and review.

## Prerequisites

- Python 3.9+
- Node.js 18+
- Redis (for Celery)
- Tesseract OCR (`sudo apt-get install tesseract-ocr libtesseract-dev`)
- Poppler (`sudo apt-get install poppler-utils`)

## Setup

1. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

## Running the Application

**Important:** All backend commands must be run from the **project root** directory to ensure imports work correctly.

1. **Start Redis**
   ```bash
   redis-server --daemonize yes
   ```

2. **Start Backend Worker (Celery)**
   ```bash
   # Run from project root
   celery -A backend.celery_app worker --loglevel=info
   ```

3. **Start Backend API**
   ```bash
   # Run from project root
   uvicorn backend.main:app --host 0.0.0.0 --port 8000
   ```

4. **Start Frontend**
   ```bash
   cd frontend
   npm run dev
   ```

5. Access the app at `http://localhost:3000`.

## Configuration & API Keys

The application uses environment variables for configuration. You can set these in a `.env` file or export them in your shell.

- `OPENAI_API_KEY`: Your OpenAI API key for translation.
- `GEMINI_API_KEY`: Your Google Gemini API key for review.
- `MOCK_LLM`: Set to `true` (default) to use mock responses. Set to `false` to use real APIs.

Example:
```bash
export OPENAI_API_KEY="sk-..."
export GEMINI_API_KEY="AIza..."
export MOCK_LLM="false"
```

To enable the real integration, you must update `backend/llm.py` to uncomment the actual API calls (currently placeholders) and install necessary SDKs (`openai`, `google-generativeai`).

## Migrating to Google Vision OCR

Currently, the project uses **Tesseract** (Open Source) for OCR. To switch to **Google Cloud Vision**:

1.  **Install Client Library:**
    ```bash
    pip install google-cloud-vision
    ```
2.  **Authentication:**
    Set `GOOGLE_APPLICATION_CREDENTIALS` to your service account JSON file path.

3.  **Update Code (`backend/ocr.py`):**
    Replace the `ocr_page` function with a Google Vision implementation.

    ```python
    from google.cloud import vision
    import io

    client = vision.ImageAnnotatorClient()

    def ocr_page(image: Any) -> Dict[str, Any]:
        # Convert PIL image to bytes
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        content = img_byte_arr.getvalue()

        image_vision = vision.Image(content=content)
        response = client.text_detection(image=image_vision)

        # Extract full text and average confidence (simplified)
        full_text = response.full_text_annotation.text

        # Calculate confidence from blocks/paragraphs if needed
        # Google Vision provides confidence per symbol/word

        return {
            "text": full_text,
            "confidence": 0.99 # Placeholder or calculated
        }
    ```

4.  **Cost:** Be aware that Google Vision is a paid service.
