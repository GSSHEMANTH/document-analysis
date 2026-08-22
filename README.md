# Document Extraction & Structuring Agent

This project is a polished, production-grade Document Extraction & Structuring Agent web application developed for the Supervity Forward Deployed Engineer technical assessment. It classifies vendor documents (Invoices, Delivery Notes, and Contracts) and extracts structured JSON outputs mapped to strictly defined Pydantic schemas. It gracefully handles low-quality/scanned documents and calculates an explainable confidence score to flag documents requiring human verification.

---

## 1. Project Overview & Problem Statement
Organizations receive large volumes of vendor documents (invoices, delivery slips, purchase orders, agreements) in various physical and digital formats (PDFs, scans, photos, tables). Manually verifying and entry-typing these documents is error-prone and scales poorly.

This project implements a multi-stage **AI Document Agent** that:
1. **Classifies** a file into `invoice`, `delivery_note`, `contract`, or `unknown` using layout and content features.
2. **Extracts** structured JSON matching specific Pydantic schemas without inventing (hallucinating) missing values.
3. **Robustly Fallbacks** to visual extraction if a PDF contains unselectable text (scanned page).
4. **Evaluates Confidence** using a transparent formula and flags records containing critical missing values or readability warnings for **Human Review**.

---

## 2. Why Streamlit Instead of React?
Streamlit was selected for this assessment because:
* **Focus on Intelligence:** The assessment evaluates document intelligence, OCR quality, pipeline orchestration, schema design, and error recovery—not front-end component state management.
* **Rapid Prototyping:** Streamlit enables a fully interactive, responsive web dashboard with sidebar configurations, visual document previews, metrics cards, and structured JSON viewers within single-digit Python code lines.
* **Unified Codebase:** Keeps deployment and testing extremely simple for a 5-minute interview/demo; there's no need to spin up separate Express backends and Webpack/Vite bundlers.

---

## 3. Technology Stack
* **Python 3.11+** - Core language.
* **Streamlit** - Frontend UI and dashboard.
* **Gemini API (`google-genai` SDK)** - Modern official client using `gemini-2.5-flash` for multimodal classification and structured JSON schema extraction.
* **PyMuPDF (`fitz`)** - Efficient text density checking and fast native page-to-image rendering (avoiding complex external OS binary dependencies like Poppler).
* **Pillow** - Image manipulation (used to generate mock files and resize inputs).
* **Pydantic v2** - Strict structure mapping, schema validation, and null-safety.
* **python-dotenv** - Local environment variable configuration.
* **Pytest** - Automated testing suite mocking API calls.

---

## 4. Pipeline Architecture
The document processing follows a clean, decoupled multi-stage architecture:

```
[Document Upload] 
       ↓
[Document Pre-processing / Text Density Check] -> Detects scanned PDFs / low text
       ↓
[Document Classification]                      -> gemini-2.5-flash JSON classification
       ↓
[Schema & Prompt Selection]                    -> Mapped to Invoice, Delivery Note, or Contract
       ↓
[Multimodal Structured Extraction]             -> gemini-2.5-flash structured extraction
       ↓
[Pydantic Validation]                          -> Model instantiation and type checks
       ↓
[Confidence Scoring & Review Evaluation]       -> Weights completeness & readability
       ↓
[Interactive Summary Dashboard UI]            -> Multi-metric dashboard & JSON side-by-side
```

---

## 5. Folder Structure
```
document-agent/
│
├── app.py                  # Streamlit Web Application Dashboard
├── requirements.txt        # Package Dependencies
├── .env.example            # Environment template
├── README.md               # Documentation
├── .gitignore              # Ignored files
│
├── src/
│   ├── __init__.py         # Package exporter
│   ├── classifier.py       # Classifier wrapper using google-genai
│   ├── extractor.py        # Structured Pydantic extractor using google-genai
│   ├── schemas.py          # Pydantic data schemas (Invoice, DeliveryNote, Contract, ClassificationResult)
│   ├── processor.py        # Orchestration pipeline manager
│   ├── confidence.py       # Confidence score & Review logic
│   ├── prompts.py          # LLM System & User instructions
│   └── utils.py            # PDF text check, page rendering, MIME helper
│
├── generate_samples.py     # Automates sample creation for demo mode
├── data/                   # Generated sample document directories (invoices, contracts, etc.)
└── tests/
    ├── test_classifier.py  # Mocked classifier tests
    ├── test_schemas.py     # Schema structures tests
    └── test_processor.py   # Full pipeline logic mocking tests
```

---

## 6. Confidence & Review Logic Strategy
Rather than reporting arbitrary model probabilities, this project computes an explainable confidence score:

$$\text{Confidence} = \text{Classification Confidence} \times \text{Completeness Score} \times \text{Readability Multiplier}$$

* **Classification Confidence:** Probability returned directly by the Gemini classifier.
* **Completeness Score:** Measures how many required fields were extracted. 
  $$\text{Completeness} = (\text{\% of filled critical fields} \times 0.70) + (\text{\% of filled non-critical fields} \times 0.30)$$
  * *Critical fields:* Number, date, total, vendor name, items list.
  * *Non-critical fields:* Addresses, terms, value, non-mandatory dates.
* **Readability Multiplier:** `1.0` for digitally-generated documents; `0.80` penalty for scanned/low-text PDFs or low-resolution images.

### Decision Status Table:
* **High Confidence (Score $\ge 0.85$):** Passed. No critical fields missing, no quality warnings.
* **Medium Confidence (Score $0.60$ - $0.84$):** Processed. Minor warnings or non-critical fields missing.
* **Needs Review (Score $< 0.60$ or any critical field missing):** Flags in red to prompt manual verification.
* **Failed:** Critical error or complete validation failure.

---

## 7. Installation & How to Run

### Step 1: Clone and Navigate to Directory
```powershell
cd C:\Users\heman\.gemini\antigravity\scratch\document-agent
```

### Step 2: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 3: Configure Environment Variable
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```
Alternatively, you can input the API key directly in the sidebar textbox of the running Streamlit app.

### Step 4: Run Sample Document Generator
```powershell
python generate_samples.py
```
*Note: If you skip this, the Streamlit app will auto-generate the sample files upon first load.*

### Step 5: Start Streamlit App
```powershell
streamlit run app.py
```

### Step 6: Run Tests
```powershell
pytest tests/
```

---

## 8. Supported Document Types & Sample Details
1. **Invoice:** Contains issue date, vendor/customer, totals, and line item tables.
2. **Delivery Note:** Contains quantities, item descriptions, receipt dates, shipping locations, PO numbers (no prices).
3. **Contract:** Paragraph-heavy agreements, NDA, consulting agreement, dates, parties, values.
4. **Low-Quality Invoice:** Umbrella Corp PNG image. It is rotated by 3.5 degrees, blurred, features handwritten notes in red ink, and has illegible pricing for one item. Demonstrates visual OCR fallback recovery.

---

## 9. Error Handling
* **Corrupted / Empty Files:** Catches PyMuPDF library open errors and flags status as "Failed" with user-friendly logs (no raw stack traces).
* **Missing API Key:** Warns clearly on the screen and sidebar; blocks execution until provided.
* **Malformed JSON Responses:** Catches schema validation errors and falls back to rendering page images to retry extraction.
* **Zero Selectable Text:** Automatically catches image-only PDFs, switches pipeline flags, and processes pages multimodally without throwing exceptions.
