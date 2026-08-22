import os
import io
import logging
import streamlit as st
import pandas as pd
from PIL import Image
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import local modules
from src.processor import DocumentProcessor
from src.utils import convert_pdf_to_images

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Document Extraction & Structuring Agent",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS for rich aesthetics
st.markdown("""
<style>
    .main {
        background-color: #F8FAFC;
    }
    .metric-card {
        background-color: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1px solid #E2E8F0;
        text-align: center;
    }
    .metric-val {
        font-size: 2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 5px;
    }
    .metric-label {
        font-size: 0.875rem;
        color: #64748B;
        font-weight: 500;
    }
    .badge {
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
    }
    .badge-high { background-color: #DEF7EC; color: #03543F; }
    .badge-medium { background-color: #FEF08A; color: #713F12; }
    .badge-review { background-color: #FFEDD5; color: #9A3412; }
    .badge-failed { background-color: #FDE8E8; color: #9B1C1C; }
</style>
""", unsafe_allow_html=True)

# Auto-generate sample documents if not present
sample_invoice_path = "data/invoices/invoice_1.pdf"
if not os.path.exists(sample_invoice_path):
    logger.info("Demo files not found. Running sample generator...")
    try:
        import generate_samples
        generate_samples.generate_all()
    except Exception as e:
        logger.error(f"Error auto-generating demo files: {e}")

# Session State Initialization
if "processed_results" not in st.session_state:
    st.session_state.processed_results = {}
if "selected_doc" not in st.session_state:
    st.session_state.selected_doc = None

# Sidebar Configuration
st.sidebar.image("https://img.icons8.com/clouds/100/document.png", width=80)
st.sidebar.title("Configuration & Upload")

# API Key Validation
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Allow manual entry in sidebar if not in environment
    api_key = st.sidebar.text_input("Enter Gemini API Key", type="password", help="Set GEMINI_API_KEY environment variable or enter it here.")
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key

if api_key:
    st.sidebar.success("🔑 Gemini API: Connected", icon="✅")
else:
    st.sidebar.error("🔑 Gemini API: Key Missing", icon="⚠️")
    st.sidebar.info("Please set the `GEMINI_API_KEY` in your environment or enter it above to enable extraction.")

# Supported Formats
st.sidebar.subheader("Upload Documents")
uploaded_files = st.sidebar.file_uploader(
    "Choose PDF or Image files",
    type=["pdf", "png", "jpg", "jpeg"],
    accept_multiple_files=True
)

# Demo Selector
st.sidebar.subheader("Or Try Demo Documents")
demo_mapping = {
    "Select a demo document...": None,
    "Invoice 1: ACME Corp (PDF)": "data/invoices/invoice_1.pdf",
    "Invoice 2: Stark Industries (PDF)": "data/invoices/invoice_2.pdf",
    "Delivery Note 1: Globex Corp (PDF)": "data/delivery_notes/delivery_note_1.pdf",
    "Delivery Note 2: Cyberdyne Systems (PDF)": "data/delivery_notes/delivery_note_2.pdf",
    "Contract 1: Hooli NDA (PDF)": "data/contracts/contract_1.pdf",
    "Contract 2: Tyrell Corp (PDF)": "data/contracts/contract_2.pdf",
    "Low-Quality Document: Umbrella Corp (PNG)": "data/low_quality/low_quality_invoice.png"
}
selected_demo = st.sidebar.selectbox("Load Pre-generated Sample", list(demo_mapping.keys()))

process_btn = st.sidebar.button("Process Documents", type="primary", disabled=not api_key)

# App Title Header
st.title("📄 Document Extraction & Structuring Agent")
st.caption("AI-powered vendor document classification and structured extraction")

# Action: Process Documents
if process_btn:
    files_to_process = []
    
    # Check upload first, then demo
    if uploaded_files:
        for file in uploaded_files:
            files_to_process.append((file.name, file.getvalue()))
    elif selected_demo and demo_mapping[selected_demo]:
        filepath = demo_mapping[selected_demo]
        filename = os.path.basename(filepath)
        with open(filepath, "rb") as f:
            files_to_process.append((filename, f.read()))
            
    if not files_to_process:
        st.warning("Please upload a document or select a demo document to process.")
    else:
        with st.spinner("Processing documents in progress..."):
            try:
                processor = DocumentProcessor(api_key=api_key)
                for name, bytes_data in files_to_process:
                    res = processor.process_document(name, bytes_data)
                    # Add original bytes for rendering in the details section
                    res["original_bytes"] = bytes_data
                    st.session_state.processed_results[name] = res
                
                # Automatically select the first processed document
                if files_to_process:
                    st.session_state.selected_doc = files_to_process[0][0]
                
                st.success("Successfully processed all documents!")
            except Exception as ex:
                st.error(f"Pipeline error: {str(ex)}")

# Dashboard Display
if st.session_state.processed_results:
    results_list = list(st.session_state.processed_results.values())
    
    # 1. Metric Cards
    total_docs = len(results_list)
    success_docs = sum(1 for r in results_list if r["confidence_status"] in ["High Confidence", "Medium Confidence"])
    review_docs = sum(1 for r in results_list if r["review_required"])
    failed_docs = sum(1 for r in results_list if r["confidence_status"] == "Failed")
    
    # Calculate average confidence
    valid_scores = [r["confidence_score"] for r in results_list if r["confidence_status"] != "Failed"]
    avg_conf = (sum(valid_scores) / len(valid_scores)) * 100 if valid_scores else 0.0

    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{total_docs}</div><div class="metric-label">Total Documents</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color: #059669;">{success_docs}</div><div class="metric-label">Successfully Processed</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color: #D97706;">{review_docs}</div><div class="metric-label">Needs Human Review</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color: #DC2626;">{failed_docs}</div><div class="metric-label">Failed</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{avg_conf:.1f}%</div><div class="metric-label">Average Confidence</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    # 2. Main Processed Documents Table
    st.subheader("📋 Processing Summary Table")
    
    table_data = []
    for r in results_list:
        table_data.append({
            "Filename": r["filename"],
            "Detected Type": r["document_type"].upper().replace('_', ' '),
            "Confidence Score": f"{r['confidence_score'] * 100:.0f}%",
            "Confidence Status": r["confidence_status"],
            "Review Required": "⚠️ YES" if r["review_required"] else "✅ NO"
        })
    
    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown("---")

    # 3. Document Details Section
    st.subheader("🔍 Document Detail & Verification Viewer")
    
    selected_name = st.selectbox(
        "Select processed document to inspect details:",
        options=list(st.session_state.processed_results.keys()),
        index=list(st.session_state.processed_results.keys()).index(st.session_state.selected_doc) if st.session_state.selected_doc in st.session_state.processed_results else 0
    )
    
    if selected_name:
        st.session_state.selected_doc = selected_name
        doc_res = st.session_state.processed_results[selected_name]
        
        detail_col1, detail_col2 = st.columns([1, 1])
        
        # Left Side: Document Preview (multimodal feel)
        with detail_col1:
            st.markdown(f"#### 📄 File Preview: `{doc_res['filename']}`")
            file_bytes = doc_res["original_bytes"]
            mime = doc_res["filename"].split('.')[-1].lower()
            
            if mime == 'pdf':
                images = convert_pdf_to_images(file_bytes, dpi=100)
                if images:
                    # Show first page preview
                    img = Image.open(io.BytesIO(images[0]))
                    st.image(img, caption="Document First Page Preview", use_container_width=True)
                else:
                    st.warning("Could not render PDF preview.")
            elif mime in ['png', 'jpg', 'jpeg']:
                st.image(file_bytes, caption="Document Image Preview", use_container_width=True)
            else:
                st.info("No preview available for this file type.")

        # Right Side: Structured Extraction Output
        with detail_col2:
            st.markdown("#### ⚡ AI Agent Insights")
            
            # Confidence Status Badge Display
            status = doc_res["confidence_status"]
            if status == "High Confidence":
                st.markdown('<span class="badge badge-high">✅ High Confidence</span>', unsafe_allow_html=True)
            elif status == "Medium Confidence":
                st.markdown('<span class="badge badge-medium">⚠️ Medium Confidence</span>', unsafe_allow_html=True)
            elif status == "Needs Review":
                st.markdown('<span class="badge badge-review">🟠 Needs Review</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-failed">🔴 Failed</span>', unsafe_allow_html=True)
            
            st.write(f"**Calculated Score:** `{doc_res['confidence_score']*100:.0f}%` | **Classification Type:** `{doc_res['document_type'].upper()}` (`{doc_res['classification_confidence']*100:.0f}%` confidence)")
            st.write(f"**Classification Reason:** *{doc_res['classification_reason']}*")
            
            # Warnings / Alerts
            if doc_res["warnings"]:
                st.warning("\n".join([f"• {w}" for w in doc_res["warnings"]]))
                
            # Missing critical and non-critical fields
            tab_missing, tab_summary = st.tabs(["Missing Fields Analysis", "Human-Readable Summary"])
            
            with tab_missing:
                col_mc, col_mnc = st.columns(2)
                with col_mc:
                    st.write("**Missing Critical Fields:**")
                    if doc_res["missing_critical_fields"]:
                        for f in doc_res["missing_critical_fields"]:
                            st.write(f"❌ `{f}`")
                    else:
                        st.write("✅ None")
                with col_mnc:
                    st.write("**Missing Non-Critical Fields:**")
                    if doc_res["missing_non_critical_fields"]:
                        for f in doc_res["missing_non_critical_fields"]:
                            st.write(f"❓ `{f}`")
                    else:
                        st.write("✅ None")
            
            with tab_summary:
                data = doc_res["extracted_data"]
                if not data:
                    st.error("No extracted data. Processing was unsuccessful.")
                else:
                    if doc_res["document_type"] == "invoice":
                        st.markdown(f"""
                        **Vendor Name:** {data.get('vendor_name') or 'N/A'}  
                        **Invoice #:** {data.get('invoice_number') or 'N/A'}  
                        **Date:** {data.get('invoice_date') or 'N/A'}  
                        **Total Amount:** `{data.get('currency') or 'USD'} {data.get('total') or 'N/A'}`  
                        **Line Items Count:** {len(data.get('line_items') or [])} items  
                        """)
                    elif doc_res["document_type"] == "delivery_note":
                        st.markdown(f"""
                        **Sender:** {data.get('vendor_name') or 'N/A'}  
                        **Delivery Slip #:** {data.get('delivery_note_number') or 'N/A'}  
                        **Delivery Date:** {data.get('delivery_date') or 'N/A'}  
                        **PO Number:** {data.get('purchase_order_number') or 'N/A'}  
                        **Total Items:** {len(data.get('items') or [])} items  
                        """)
                    elif doc_res["document_type"] == "contract":
                        st.markdown(f"""
                        **Title:** {data.get('contract_title') or 'N/A'}  
                        **Parties:** {', '.join(data.get('parties') or []) or 'N/A'}  
                        **Effective Date:** {data.get('effective_date') or 'N/A'}  
                        **Contract Value:** `{data.get('currency') or 'USD'} {data.get('contract_value') or 'N/A'}`  
                        """)
            
            # JSON Code Viewer
            st.markdown("#### ⚙️ Extracted Pydantic JSON")
            st.json(doc_res["extracted_data"] or {})

else:
    # Splash screen when no documents are loaded
    st.info("👈 Use the sidebar to upload your documents (PDFs, Images) or load a demo sample document, then click **Process Documents** to run the agent extraction pipeline.")
    
    st.markdown("""
    ### About the Agent Pipeline
    This extraction system uses a multi-stage deterministic + LLM orchestration pattern:
    
    1. **Pre-processing / OCR Quality Check (Deterministic):** PyMuPDF evaluates character density of incoming PDFs. If character counts are low or empty (scanned docs), it flags the document as scanned and falls back to visual page rendering.
    2. **Document Classification (LLM):** Direct multimodal classification via `gemini-2.5-flash` utilizing Pydantic JSON schema constraints, returning the category and classification confidence.
    3. **Structured Extraction (LLM):** Custom JSON extraction mapping of the document according to specific Pydantic schemas (Invoice, Delivery Note, Contract).
    4. **Schema Validation & Confidence Assessment (Deterministic):** Evaluates extraction correctness, completeness, and calculates an explainable confidence score. Flags documents with missing fields or scanned formats for human review.
    """)
