"""Google Cloud Vision OCR implementation for PDF to Markdown converter."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class GoogleVisionOCREngine:
    """Google Cloud Vision API OCR engine."""
    
    def __init__(self):
        """Initialize Google Vision OCR engine."""
        self._client = None
        
    def is_available(self) -> bool:
        """Check if Google Vision API is available."""
        try:
            from google.cloud import vision
            # Check if credentials are set
            creds_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
            if not creds_path or not os.path.exists(creds_path):
                return False
            return True
        except ImportError:
            return False
    
    def extract_text(self, image_path: Path) -> str:
        """Extract text using Google Cloud Vision API."""
        if not self.is_available():
            raise RuntimeError(
                "Google Cloud Vision is not available. "
                "Install google-cloud-vision and set GOOGLE_APPLICATION_CREDENTIALS in .env"
            )
        
        from google.cloud import vision
        
        # Initialize client (cached)
        if self._client is None:
            self._client = vision.ImageAnnotatorClient()
        
        # Read image file
        with open(image_path, 'rb') as image_file:
            content = image_file.read()
        
        image = vision.Image(content=content)
        
        # Use document_text_detection for better handwriting recognition
        response = self._client.document_text_detection(image=image)
        
        if response.error.message:
            raise Exception(f'Google Vision API error: {response.error.message}')
        
        # Extract full text
        if response.full_text_annotation:
            return response.full_text_annotation.text
        
        return ""


def get_ocr_engine() -> GoogleVisionOCREngine:
    """Get the OCR engine (Google Cloud Vision only)."""
    engine = GoogleVisionOCREngine()
    if not engine.is_available():
        raise RuntimeError(
            "Google Cloud Vision is not available. Please:\n"
            "1. Install dependencies: uv pip install google-cloud-vision python-dotenv\n"
            "2. Create a Google Cloud project with billing enabled\n"
            "3. Enable the Vision API\n"
            "4. Create a service account and download the JSON key\n"
            "5. Set GOOGLE_APPLICATION_CREDENTIALS in your .env file"
        )
    return engine