import pytest
from pydantic import ValidationError
from src.schemas import Invoice, DeliveryNote, Contract, ClassificationResult, InvoiceLineItem

def test_classification_result_validation():
    # Test valid classification
    res = ClassificationResult(
        document_type="invoice",
        confidence=0.95,
        reason="Has invoice number"
    )
    assert res.document_type == "invoice"
    assert res.confidence == 0.95
    assert res.reason == "Has invoice number"

    # Test invalid classification category
    with pytest.raises(ValidationError):
        ClassificationResult(
            document_type="random_receipt",  # Invalid type
            confidence=0.95,
            reason="Has receipt number"
        )

def test_invoice_schema_defaults():
    # Test default values for Invoice are None or empty lists
    inv = Invoice()
    assert inv.document_type == "invoice"
    assert inv.invoice_number is None
    assert inv.invoice_date is None
    assert inv.line_items == []

def test_invoice_with_items():
    item = InvoiceLineItem(description="Widget", quantity=2, unit_price=10.0, amount=20.0)
    inv = Invoice(
        invoice_number="INV-001",
        vendor_name="Vendor Inc",
        total=20.0,
        line_items=[item]
    )
    assert len(inv.line_items) == 1
    assert inv.line_items[0].description == "Widget"
    assert inv.total == 20.0

def test_delivery_note_defaults():
    dn = DeliveryNote()
    assert dn.document_type == "delivery_note"
    assert dn.delivery_note_number is None
    assert dn.items == []

def test_contract_defaults():
    c = Contract()
    assert c.document_type == "contract"
    assert c.contract_title is None
    assert c.parties == []
