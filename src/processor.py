import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel

from .classifier import DocumentClassifier
from .extractor import DocumentExtractor
from .confidence import evaluate_extraction_confidence
from .utils import get_mime_type, detect_pdf_text_density, convert_pdf_to_images
from .schemas import ClassificationResult

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Orchestrates the multi-stage document classification and data extraction pipeline."""

    def __init__(self, api_key: Optional[str] = None):
        self.classifier = DocumentClassifier(api_key=api_key)
        self.extractor = DocumentExtractor(api_key=api_key)

    def process_document(self, filename: str, file_bytes: bytes) -> Dict[str, Any]:
        """
        Processes an uploaded document through the classification & extraction pipeline.
        Gracefully handles scanned, low-quality, and malformed files.
        """
        mime_type = get_mime_type(filename)
        is_low_quality = False
        warnings = []
        
        # Initialize default payload values
        classification_res = ClassificationResult(
            document_type="unknown",
            confidence=0.0,
            reason="Unprocessed"
        )
        extracted_data = None
        error_message = None

        try:
            # 1. Document Preprocessing / Quality Detection
            if mime_type == 'application/pdf':
                char_count, is_scanned = detect_pdf_text_density(file_bytes)
                if is_scanned:
                    is_low_quality = True
                    logger.warning(f"Low text density detected in PDF '{filename}'. Treating as scanned.")
                    warnings.append(f"Scanned PDF warning: Selectable character count is very low ({char_count} chars).")
            elif mime_type.startswith('image/'):
                # direct image input is treated as scanned/OCR process
                is_low_quality = True
                
            # 2. Document Classification
            try:
                classification_res = self.classifier.classify_document(file_bytes, mime_type)
            except Exception as ce:
                logger.error(f"Classification failed for {filename}: {ce}")
                warnings.append(f"Classification API failed: {str(ce)}")
                classification_res = ClassificationResult(
                    document_type="unknown",
                    confidence=0.0,
                    reason=f"Classification failed: {str(ce)}"
                )

            # 3. Document Extraction
            doc_type = classification_res.document_type
            if doc_type != "unknown":
                try:
                    # Attempt normal extraction
                    extracted_data = self.extractor.extract_structured_data(
                        file_bytes=file_bytes,
                        mime_type=mime_type,
                        document_type=doc_type
                    )
                except Exception as ee:
                    logger.warning(f"Primary extraction failed for {filename}, trying visual fallback: {ee}")
                    warnings.append(f"Primary extraction failed: {str(ee)}")
                    
                    # Fallback: if it's a PDF, render first page as PNG and try extraction
                    if mime_type == 'application/pdf':
                        try:
                            images = convert_pdf_to_images(file_bytes)
                            if images:
                                logger.info("Attempting extraction using rendered page image...")
                                is_low_quality = True  # Flag as low quality / visual fallback
                                extracted_data = self.extractor.extract_structured_data(
                                    file_bytes=images[0],
                                    mime_type='image/png',
                                    document_type=doc_type
                                )
                                warnings.append("Structured data recovered using page image fallback extraction.")
                            else:
                                raise RuntimeError("PDF page image rendering returned no pages.")
                        except Exception as fe:
                            logger.error(f"Fallback visual extraction also failed: {fe}")
                            error_message = f"Extraction failure (primary & fallback): {str(fe)}"
                    else:
                        error_message = f"Extraction failure: {str(ee)}"

            # 4. Confidence and Review evaluation
            conf_details = evaluate_extraction_confidence(
                classification=classification_res,
                extracted_data=extracted_data,
                is_low_quality=is_low_quality
            )
            
            # Combine warnings
            all_warnings = warnings + conf_details["warnings"]

            return {
                "filename": filename,
                "document_type": classification_res.document_type,
                "classification_confidence": classification_res.confidence,
                "classification_reason": classification_res.reason,
                "extracted_data": extracted_data.model_dump() if extracted_data else None,
                "confidence_score": conf_details["score"],
                "confidence_status": conf_details["status"],
                "warnings": list(set(all_warnings)),  # deduplicate
                "missing_critical_fields": conf_details["missing_critical_fields"],
                "missing_non_critical_fields": conf_details["missing_non_critical_fields"],
                "is_low_quality": is_low_quality,
                "review_required": conf_details["review_required"],
                "error_message": error_message
            }

        except Exception as e:
            logger.error(f"Fatal error processing document {filename}: {e}")
            return {
                "filename": filename,
                "document_type": "unknown",
                "classification_confidence": 0.0,
                "classification_reason": "Fatal pipeline error",
                "extracted_data": None,
                "confidence_score": 0.0,
                "confidence_status": "Failed",
                "warnings": [f"Fatal processing error: {str(e)}"],
                "missing_critical_fields": [],
                "missing_non_critical_fields": [],
                "is_low_quality": is_low_quality,
                "review_required": True,
                "error_message": str(e)
            }
