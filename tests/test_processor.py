import pytest
from unittest.mock import MagicMock, patch
from src.processor import DocumentProcessor
from src.schemas import ClassificationResult, Invoice

@pytest.fixture
def mock_genai():
    with patch("src.classifier.genai") as mock_genai_class, \
         patch("src.extractor.genai") as mock_extractor_class:
        
        # Setup mock client for classifier
        mock_classifier_client = MagicMock()
        mock_genai_class.Client.return_value = mock_classifier_client
        
        # Setup mock client for extractor
        mock_extractor_client = MagicMock()
        mock_extractor_class.Client.return_value = mock_extractor_client
        
        yield mock_classifier_client, mock_extractor_client

def test_processor_success_flow(mock_genai):
    mock_class_client, mock_extract_client = mock_genai
    
    # 1. Mock classification response
    mock_class_response = MagicMock()
    mock_class_response.text = '{"document_type": "invoice", "confidence": 0.95, "reason": "Contains invoice number"}'
    mock_class_client.models.generate_content.return_value = mock_class_response
    
    # 2. Mock extraction response
    mock_extract_response = MagicMock()
    mock_extract_response.text = (
        '{"document_type": "invoice", "invoice_number": "INV-101", '
        '"invoice_date": "2026-08-20", "vendor_name": "ABC Corp", '
        '"vendor_address": "123 Street", "customer_name": "John Doe", '
        '"currency": "USD", "subtotal": 500.00, "tax": 0.00, "total": 500.00, '
        '"line_items": [{"description": "Item 1", "quantity": 1.0, "unit_price": 500.00, "tax": 0.0, "amount": 500.0}]}'
    )
    mock_extract_client.models.generate_content.return_value = mock_extract_response
    
    # Run the processor mocking PDF density check
    with patch("src.processor.detect_pdf_text_density", return_value=(100, False)):
        processor = DocumentProcessor(api_key="fake-api-key")
        result = processor.process_document("test_invoice.pdf", b"pdf_data_bytes")
    
    assert result["document_type"] == "invoice"
    assert result["classification_confidence"] == 0.95
    assert result["extracted_data"]["invoice_number"] == "INV-101"
    assert result["extracted_data"]["total"] == 500.00
    assert result["confidence_status"] == "High Confidence"
    assert result["review_required"] is False
    assert len(result["warnings"]) == 0

def test_processor_unknown_document(mock_genai):
    mock_class_client, mock_extract_client = mock_genai
    
    # Mock classification as unknown
    mock_class_response = MagicMock()
    mock_class_response.text = '{"document_type": "unknown", "confidence": 0.40, "reason": "No matched pattern"}'
    mock_class_client.models.generate_content.return_value = mock_class_response
    
    processor = DocumentProcessor(api_key="fake-api-key")
    result = processor.process_document("unknown.pdf", b"pdf_data_bytes")
    
    assert result["document_type"] == "unknown"
    assert result["extracted_data"] is None
    assert result["confidence_score"] == 0.0
    assert result["review_required"] is True
    assert result["confidence_status"] == "Needs Review"
