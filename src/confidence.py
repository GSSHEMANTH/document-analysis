import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from .schemas import ClassificationResult, Invoice, DeliveryNote, Contract

logger = logging.getLogger(__name__)

# Define critical and non-critical fields for completeness check
CRITICAL_FIELDS = {
    "invoice": ["invoice_number", "invoice_date", "vendor_name", "total"],
    "delivery_note": ["delivery_note_number", "delivery_date", "vendor_name", "items"],
    "contract": ["contract_title", "parties", "effective_date"]
}

NON_CRITICAL_FIELDS = {
    "invoice": ["vendor_address", "customer_name", "currency", "subtotal", "tax", "line_items"],
    "delivery_note": ["customer_name", "purchase_order_number", "delivery_address"],
    "contract": ["contract_number", "expiry_date", "contract_value", "currency", "payment_terms", "key_obligations", "termination_terms"]
}

def evaluate_extraction_confidence(
    classification: ClassificationResult,
    extracted_data: Optional[BaseModel],
    is_low_quality: bool = False
) -> Dict[str, Any]:
    """
    Evaluates extraction confidence, identifies missing fields,
    generates warnings, and flags if human review is needed.
    
    Formula:
      Confidence = ClassificationConfidence * CompletenessScore * ReadabilityMultiplier
      
    Where:
      - ClassificationConfidence: from LLM classifier (0.0 to 1.0)
      - CompletenessScore: weighted score based on present fields:
          - 70% weight for critical fields
          - 30% weight for non-critical fields
      - ReadabilityMultiplier: 1.0 for clean docs, 0.8 for low-quality / scanned docs.
    """
    warnings = []
    missing_critical = []
    missing_non_critical = []

    # 1. Handle Unknown / Failed extraction upfront
    if classification.document_type == "unknown":
        return {
            "score": 0.0,
            "status": "Needs Review",
            "warnings": ["Document category could not be classified. Human review required."],
            "missing_critical_fields": [],
            "missing_non_critical_fields": [],
            "completeness_score": 0.0,
            "readability_multiplier": 0.8 if is_low_quality else 1.0,
            "review_required": True
        }

    if extracted_data is None:
        return {
            "score": 0.0,
            "status": "Failed",
            "warnings": ["Extraction failed completely or returned no valid data."],
            "missing_critical_fields": [],
            "missing_non_critical_fields": [],
            "completeness_score": 0.0,
            "readability_multiplier": 0.8 if is_low_quality else 1.0,
            "review_required": True
        }

    doc_type = classification.document_type
    crit_fields = CRITICAL_FIELDS.get(doc_type, [])
    non_crit_fields = NON_CRITICAL_FIELDS.get(doc_type, [])

    # Get attributes from Pydantic model
    extracted_dict = extracted_data.model_dump()

    # Calculate Critical Fields Completeness
    filled_critical = 0
    for field in crit_fields:
        val = extracted_dict.get(field)
        # Handle lists specifically
        if isinstance(val, list):
            if len(val) > 0:
                filled_critical += 1
            else:
                missing_critical.append(field)
        elif val is not None and str(val).strip() != "":
            filled_critical += 1
        else:
            missing_critical.append(field)

    crit_score = (filled_critical / len(crit_fields)) if crit_fields else 1.0

    # Calculate Non-Critical Fields Completeness
    filled_non_critical = 0
    for field in non_crit_fields:
        val = extracted_dict.get(field)
        if isinstance(val, list):
            if len(val) > 0:
                filled_non_critical += 1
            else:
                missing_non_critical.append(field)
        elif val is not None and str(val).strip() != "":
            filled_non_critical += 1
        else:
            missing_non_critical.append(field)

    non_crit_score = (filled_non_critical / len(non_crit_fields)) if non_crit_fields else 1.0

    # Weighted Completeness Score: 70% critical fields, 30% non-critical fields
    completeness_score = (crit_score * 0.70) + (non_crit_score * 0.30)

    # Readability Multiplier
    readability_multiplier = 0.80 if is_low_quality else 1.0
    if is_low_quality:
        warnings.append("Document identified as low-quality (scanned/low-text density/rotated). Confidence score penalized.")

    # Calculate Final Confidence Score
    final_score = round(classification.confidence * completeness_score * readability_multiplier, 2)

    # Identify Warnings
    if classification.confidence < 0.75:
        warnings.append(f"Low classification confidence: {classification.confidence:.2f} ({classification.reason})")

    if missing_critical:
        warnings.append(f"Missing critical fields: {', '.join(missing_critical)}")

    # Specific business rules warnings
    if doc_type == "invoice":
        total = extracted_dict.get("total")
        subtotal = extracted_dict.get("subtotal")
        tax = extracted_dict.get("tax")
        if total is not None and subtotal is not None:
            expected_tax = tax or 0.0
            if abs(total - (subtotal + expected_tax)) > 0.01:
                warnings.append("Arithmetic mismatch: Subtotal + Tax does not equal Grand Total.")

    # Determine Review Requirement and Status
    # Needs Review if:
    # - final score is low (< 0.60)
    # - any critical fields are missing
    # - is_low_quality is True
    # - classification confidence is low (< 0.70)
    review_required = False
    status = "High Confidence"

    if final_score < 0.60 or len(missing_critical) > 0 or is_low_quality or classification.confidence < 0.70:
        review_required = True
        status = "Needs Review"
    elif final_score < 0.85:
        status = "Medium Confidence"

    return {
        "score": final_score,
        "status": status,
        "warnings": warnings,
        "missing_critical_fields": missing_critical,
        "missing_non_critical_fields": missing_non_critical,
        "completeness_score": round(completeness_score, 2),
        "readability_multiplier": readability_multiplier,
        "review_required": review_required
    }
