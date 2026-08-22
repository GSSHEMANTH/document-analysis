from typing import List, Optional, Literal
from pydantic import BaseModel, Field

# --- Classification Schema ---

class ClassificationResult(BaseModel):
    document_type: Literal["invoice", "delivery_note", "contract", "unknown"] = Field(
        ..., description="The classified category of the document."
    )
    confidence: float = Field(
        ..., description="Confidence score of classification, between 0.0 and 1.0."
    )
    reason: str = Field(
        ..., description="Brief explanation justifying the classification."
    )


# --- Invoice Schema ---

class InvoiceLineItem(BaseModel):
    description: Optional[str] = Field(None, description="Description of the item or service.")
    quantity: Optional[float] = Field(None, description="Quantity of the item purchased.")
    unit_price: Optional[float] = Field(None, description="Price per unit of the item.")
    tax: Optional[float] = Field(None, description="Tax amount applicable to this line item.")
    amount: Optional[float] = Field(None, description="Total amount for this line item (qty * unit_price + tax).")

class Invoice(BaseModel):
    document_type: Literal["invoice"] = Field("invoice", description="Always 'invoice'.")
    invoice_number: Optional[str] = Field(None, description="The invoice identifier/number.")
    invoice_date: Optional[str] = Field(None, description="Date the invoice was issued (YYYY-MM-DD format if possible).")
    vendor_name: Optional[str] = Field(None, description="Name of the vendor/supplier.")
    vendor_address: Optional[str] = Field(None, description="Address of the vendor/supplier.")
    customer_name: Optional[str] = Field(None, description="Name of the customer/buyer.")
    currency: Optional[str] = Field(None, description="Currency code (e.g., USD, EUR, INR).")
    subtotal: Optional[float] = Field(None, description="Subtotal amount before taxes.")
    tax: Optional[float] = Field(None, description="Total tax amount.")
    total: Optional[float] = Field(None, description="Grand total amount (subtotal + tax).")
    line_items: Optional[List[InvoiceLineItem]] = Field(default_factory=list, description="List of line items in the invoice.")


# --- Delivery Note Schema ---

class DeliveryItem(BaseModel):
    description: Optional[str] = Field(None, description="Description of the item delivered.")
    quantity: Optional[float] = Field(None, description="Quantity delivered.")
    unit: Optional[str] = Field(None, description="Unit of measurement (e.g., pcs, kg, boxes).")
    item_code: Optional[str] = Field(None, description="Product code or catalog number if available.")

class DeliveryNote(BaseModel):
    document_type: Literal["delivery_note"] = Field("delivery_note", description="Always 'delivery_note'.")
    delivery_note_number: Optional[str] = Field(None, description="The delivery note identifier/number.")
    delivery_date: Optional[str] = Field(None, description="Date of delivery (YYYY-MM-DD format if possible).")
    vendor_name: Optional[str] = Field(None, description="Name of the sender/vendor.")
    customer_name: Optional[str] = Field(None, description="Name of the receiver/customer.")
    purchase_order_number: Optional[str] = Field(None, description="Associated Purchase Order (PO) number.")
    delivery_address: Optional[str] = Field(None, description="Address where the delivery was made.")
    items: Optional[List[DeliveryItem]] = Field(default_factory=list, description="List of delivered items.")


# --- Contract Schema ---

class Contract(BaseModel):
    document_type: Literal["contract"] = Field("contract", description="Always 'contract'.")
    contract_number: Optional[str] = Field(None, description="Contract number or reference ID if available.")
    contract_title: Optional[str] = Field(None, description="Official title or subject of the contract.")
    parties: Optional[List[str]] = Field(default_factory=list, description="Names of the parties involved in the contract.")
    effective_date: Optional[str] = Field(None, description="Date the contract becomes effective (YYYY-MM-DD format if possible).")
    expiry_date: Optional[str] = Field(None, description="Date the contract expires (YYYY-MM-DD format if possible).")
    contract_value: Optional[float] = Field(None, description="Monetary value of the contract, if specified.")
    currency: Optional[str] = Field(None, description="Currency code of the contract value.")
    payment_terms: Optional[str] = Field(None, description="Payment terms, schedules, or conditions.")
    key_obligations: Optional[List[str]] = Field(default_factory=list, description="Key obligations or clauses for the parties.")
    termination_terms: Optional[str] = Field(None, description="Conditions under which the contract may be terminated.")
