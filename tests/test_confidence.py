from src.schemas import ClassificationResult, Invoice, DeliveryNote, Contract, InvoiceLineItem
from src.confidence import evaluate_extraction_confidence

def test_evaluate_unknown_classification():
    class_res = ClassificationResult(
        document_type="unknown",
        confidence=0.0,
        reason="No patterns match"
    )
    eval_res = evaluate_extraction_confidence(class_res, None, is_low_quality=False)
    assert eval_res["score"] == 0.0
    assert eval_res["status"] == "Needs Review"
    assert eval_res["review_required"] is True

def test_evaluate_invoice_perfect():
    class_res = ClassificationResult(
        document_type="invoice",
        confidence=1.0,
        reason="Has invoice layout"
    )
    # Fill in all fields (critical and non-critical)
    inv = Invoice(
        invoice_number="INV-100",
        invoice_date="2026-08-20",
        vendor_name="Global Inc",
        vendor_address="123 Road",
        customer_name="John Doe",
        currency="USD",
        subtotal=100.0,
        tax=10.0,
        total=110.0,
        line_items=[InvoiceLineItem(description="Widget", quantity=1.0, unit_price=100.0, tax=10.0, amount=110.0)]
    )
    eval_res = evaluate_extraction_confidence(class_res, inv, is_low_quality=False)
    assert eval_res["score"] == 1.0
    assert eval_res["status"] == "High Confidence"
    assert eval_res["review_required"] is False
    assert len(eval_res["warnings"]) == 0

def test_evaluate_invoice_missing_critical():
    class_res = ClassificationResult(
        document_type="invoice",
        confidence=0.9,
        reason="Has invoice layout"
    )
    # Missing total (critical field)
    inv = Invoice(
        invoice_number="INV-100",
        invoice_date="2026-08-20",
        vendor_name="Global Inc"
    )
    eval_res = evaluate_extraction_confidence(class_res, inv, is_low_quality=False)
    # Completeness score is lower because a critical field is missing
    assert eval_res["score"] < 0.90
    assert "total" in eval_res["missing_critical_fields"]
    assert eval_res["status"] == "Needs Review"
    assert eval_res["review_required"] is True

def test_evaluate_low_quality_penalty():
    class_res = ClassificationResult(
        document_type="invoice",
        confidence=1.0,
        reason="Has invoice layout"
    )
    inv = Invoice(
        invoice_number="INV-100",
        invoice_date="2026-08-20",
        vendor_name="Global Inc",
        total=110.0
    )
    # Test without low quality
    eval_res_clean = evaluate_extraction_confidence(class_res, inv, is_low_quality=False)
    
    # Test with low quality
    eval_res_dirty = evaluate_extraction_confidence(class_res, inv, is_low_quality=True)
    
    assert eval_res_dirty["score"] == round(eval_res_clean["score"] * 0.80, 2)
    assert eval_res_dirty["status"] == "Needs Review"
    assert eval_res_dirty["review_required"] is True
    assert any("low-quality" in w for w in eval_res_dirty["warnings"])
