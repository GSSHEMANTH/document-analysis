import os
import logging
from typing import Optional, Union, Type
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, ValidationError

from .schemas import Invoice, DeliveryNote, Contract
from .prompts import (
    EXTRACTOR_SYSTEM_INSTRUCTION,
    INVOICE_EXTRACTOR_PROMPT,
    DELIVERY_NOTE_EXTRACTOR_PROMPT,
    CONTRACT_EXTRACTOR_PROMPT,
)

logger = logging.getLogger(__name__)

class DocumentExtractor:
    """Extracts structured data from vendor documents matching designated Pydantic schemas using Gemini."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is missing.")
        
        # Initialize Gemini Client
        self.client = genai.Client(api_key=self.api_key)

        # Mapping of document type to its prompt and schema class
        self.type_mapping = {
            "invoice": {
                "schema": Invoice,
                "prompt": INVOICE_EXTRACTOR_PROMPT
            },
            "delivery_note": {
                "schema": DeliveryNote,
                "prompt": DELIVERY_NOTE_EXTRACTOR_PROMPT
            },
            "contract": {
                "schema": Contract,
                "prompt": CONTRACT_EXTRACTOR_PROMPT
            }
        }

    def extract_structured_data(
        self, 
        file_bytes: bytes, 
        mime_type: str, 
        document_type: str
    ) -> BaseModel:
        """
        Extracts structured data from file bytes based on the determined document type.
        """
        if document_type not in self.type_mapping:
            raise ValueError(f"Unsupported or unknown document type for extraction: {document_type}")

        mapping = self.type_mapping[document_type]
        schema_class = mapping["schema"]
        user_prompt = mapping["prompt"]

        try:
            part = types.Part.from_bytes(
                data=file_bytes,
                mime_type=mime_type
            )

            # API Call with Structured Output
            response = self.client.models.generate_content(
                model='gemini-3.6-flash',
                contents=[part, user_prompt],
                config=types.GenerateContentConfig(
                    system_instruction=EXTRACTOR_SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=schema_class,
                    temperature=0.0  # Keep temperature low for high extraction precision
                )
            )

            if not response.text:
                raise ValueError("Empty response received from Gemini model during extraction.")

            # Validate and instantiate response into the schema class
            extracted_instance = schema_class.model_validate_json(response.text)
            return extracted_instance

        except ValidationError as ve:
            logger.error(f"Pydantic Validation Error during extraction of {document_type}: {ve}")
            raise RuntimeError(f"Pydantic validation failed for {document_type} schema: {str(ve)}")
        except APIError as ae:
            logger.error(f"Gemini API Error during extraction of {document_type}: {ae}")
            raise RuntimeError(f"Gemini API failure during extraction: {str(ae)}")
        except Exception as e:
            logger.error(f"Unexpected error during extraction of {document_type}: {e}")
            raise RuntimeError(f"Data extraction failed: {str(e)}")
