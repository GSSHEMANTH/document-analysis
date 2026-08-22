import os
import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# Ensure directories exist
os.makedirs("data/invoices", exist_ok=True)
os.makedirs("data/delivery_notes", exist_ok=True)
os.makedirs("data/contracts", exist_ok=True)
os.makedirs("data/low_quality", exist_ok=True)

def build_pdf(filename, story):
    """Utility to build PDF with SimpleDocTemplate."""
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    doc.build(story)

def generate_invoice_1():
    """ACME Corp Invoice - Standard layout."""
    filepath = "data/invoices/invoice_1.pdf"
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1E3A8A')
    )
    
    normal_style = styles['Normal']
    
    story = [
        Paragraph("INVOICE", title_style),
        Spacer(1, 15),
    ]
    
    # Header Info Table
    header_data = [
        [Paragraph("<b>Vendor:</b><br/>ACME Corporation<br/>123 Industrial Way<br/>Tech City, TC 10001", normal_style),
         Paragraph("<b>Invoice #:</b> INV-2026-001<br/><b>Date:</b> 2026-03-15<br/><b>Due Date:</b> 2026-04-15", normal_style)]
    ]
    t_header = Table(header_data, colWidths=[250, 250])
    t_header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_header)
    story.append(Spacer(1, 15))
    
    # Bill To
    bill_data = [
        [Paragraph("<b>Bill To:</b><br/>Wayne Enterprises<br/>1007 Mountain Drive<br/>Gotham City, GC 99120", normal_style)]
    ]
    t_bill = Table(bill_data, colWidths=[500])
    t_bill.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F3F4F6')),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_bill)
    story.append(Spacer(1, 20))
    
    # Line Items Table
    items_data = [
        ["Description", "Qty", "Unit Price", "Tax (10%)", "Total"],
        ["Advanced Graphite Micro-fiber (M-1)", "5", "150.00", "75.00", "825.00"],
        ["Titanium Alloy Plating Sheets", "2", "200.00", "40.00", "440.00"],
    ]
    t_items = Table(items_data, colWidths=[200, 60, 80, 80, 80])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,0), 'LEFT'),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E5E7EB')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F9FAFB')]),
    ]))
    story.append(t_items)
    story.append(Spacer(1, 15))
    
    # Totals Table
    totals_data = [
        ["", "Subtotal:", "$1,150.00"],
        ["", "Tax Total:", "$115.00"],
        ["", "Grand Total:", "$1,265.00"]
    ]
    t_totals = Table(totals_data, colWidths=[250, 150, 100])
    t_totals.setStyle(TableStyle([
        ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ('FONTNAME', (1,2), (2,2), 'Helvetica-Bold'),
        ('LINEABOVE', (1,2), (2,2), 1, colors.HexColor('#1E3A8A')),
    ]))
    story.append(t_totals)
    
    build_pdf(filepath, story)
    print(f"Generated {filepath}")

def generate_invoice_2():
    """Stark Industries Invoice - Alternative grid layout."""
    filepath = "data/invoices/invoice_2.pdf"
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    
    story = [
        Paragraph("<font size=28 color='#DC2626'><b>STARK INDUSTRIES</b></font>", normal),
        Paragraph("10880 Wilshire Blvd, Los Angeles, CA 90024", normal),
        Spacer(1, 20),
    ]
    
    # Title & Customer Details
    cust_data = [
        ["INVOICE FOR:", "DETAILS:"],
        ["Strategic Scientific Reserve (S.H.I.E.L.D.)\nTriskelion Headquarters\nWashington, D.C.", 
         "Invoice ID: STARK-2026-99\nDate: 2026-05-10\nCurrency: USD"]
    ]
    t_cust = Table(cust_data, colWidths=[250, 250])
    t_cust.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_cust)
    story.append(Spacer(1, 20))
    
    # Items
    items_data = [
        ["Item Code", "Item Description", "Qty", "Unit Cost ($)", "Amount ($)"],
        ["ARC-V2", "Miniaturized Arc Reactor Core (V2)", "1", "75000.00", "75000.00"],
        ["REP-BOOST", "Repulsor Stabilizer Thrust Units", "4", "2500.00", "10000.00"],
    ]
    t_items = Table(items_data, colWidths=[80, 220, 40, 80, 80])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#111827')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#D1D5DB')),
        ('PADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (1,0), (1,-1), 'LEFT'), # Left align desc
    ]))
    story.append(t_items)
    story.append(Spacer(1, 20))
    
    # Summary
    sum_data = [
        ["Subtotal:", "85000.00"],
        ["Tax (0%):", "0.00"],
        ["Total Amount Due:", "$85,000.00"]
    ]
    t_sum = Table(sum_data, colWidths=[380, 120])
    t_sum.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,2), (1,2), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,2), (1,2), colors.HexColor('#DC2626')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_sum)
    
    build_pdf(filepath, story)
    print(f"Generated {filepath}")

def generate_delivery_note_1():
    """Globex Corp Delivery Note."""
    filepath = "data/delivery_notes/delivery_note_1.pdf"
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    
    story = [
        Paragraph("<font size=20 color='#047857'><b>GLOBEX CORPORATION</b></font>", normal),
        Paragraph("Logistics and Delivery Services Division", normal),
        Spacer(1, 15),
        Paragraph("<font size=16><b>DELIVERY NOTE</b></font>", normal),
        Spacer(1, 10),
    ]
    
    info_data = [
        ["Delivery Note #:", "DN-994821", "Delivery Date:", "2026-07-12"],
        ["Purchase Order #:", "PO-77821", "Carrier:", "Globex Express"]
    ]
    t_info = Table(info_data, colWidths=[120, 130, 120, 130])
    t_info.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_info)
    story.append(Spacer(1, 15))
    
    dest_data = [
        ["SHIP FROM:", "SHIP TO:"],
        ["Globex Warehouse A\n450 Power Plant Road\nSpringfield, IL",
         "Initech Corporation\n4120 Freemont Ave\nAustin, TX 78759"]
    ]
    t_dest = Table(dest_data, colWidths=[250, 250])
    t_dest.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E6F4EA')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_dest)
    story.append(Spacer(1, 20))
    
    # Items (No pricing!)
    items_data = [
        ["Item Code", "Description", "Quantity", "Unit"],
        ["CHAIR-OFF-01", "Ergonomic Mesh Office Chair (Black)", "12", "pcs"],
        ["DESK-STD-05", "Standard Wooden Office Desk (L-Shape)", "4", "pcs"],
        ["CAB-FILE-03", "3-Drawer Metal Filing Cabinet", "2", "pcs"]
    ]
    t_items = Table(items_data, colWidths=[100, 250, 70, 80])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#047857')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#A7F3D0')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ALIGN', (2,0), (3,-1), 'CENTER'),
    ]))
    story.append(t_items)
    
    build_pdf(filepath, story)
    print(f"Generated {filepath}")

def generate_delivery_note_2():
    """Cyberdyne Systems Delivery Slip - Clean minimalist layout."""
    filepath = "data/delivery_notes/delivery_note_2.pdf"
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    
    story = [
        Paragraph("<b>CYBERDYNE SYSTEMS</b>", normal),
        Paragraph("Automated Distribution Terminal 4", normal),
        Spacer(1, 20),
        Paragraph("<font size=14><b>DELIVERY RECEIPT</b></font>", normal),
        Spacer(1, 10),
    ]
    
    # Table header info
    meta_data = [
        ["Receipt Number:", "DN-CS-800", "Date:", "2026-08-20"],
        ["Customer:", "US Department of Defense", "Project:", "Skynet Base Development"]
    ]
    t_meta = Table(meta_data, colWidths=[100, 150, 100, 150])
    t_meta.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 20))
    
    # Items
    items_data = [
        ["Item", "Quantity", "Unit Type", "Serial Range / Notes"],
        ["T-800 Neural Processor Core", "10", "units", "Series 800 - Class A"],
        ["Chassis Structural Alloy Rods", "50", "units", "Grade 5 Titanium"],
    ]
    t_items = Table(items_data, colWidths=[200, 60, 80, 160])
    t_items.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 1.5, colors.black),
        ('LINEBELOW', (0,1), (-1,-1), 0.5, colors.HexColor('#9CA3AF')),
        ('PADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (1,0), (2,-1), 'CENTER'),
    ]))
    story.append(t_items)
    
    build_pdf(filepath, story)
    print(f"Generated {filepath}")

def generate_contract_1():
    """Hooli NDA - Prose document."""
    filepath = "data/contracts/contract_1.pdf"
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ContractTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        alignment=1, # Centered
        textColor=colors.HexColor('#1E293B')
    )
    
    body_style = ParagraphStyle(
        'ContractBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        alignment=4 # Justified
    )
    
    story = [
        Paragraph("<b>MUTUAL NON-DISCLOSURE AGREEMENT</b>", title_style),
        Spacer(1, 10),
        Paragraph("Contract Number: AGR-2026-NDA-04", body_style),
        Spacer(1, 15),
        Paragraph("This Mutual Non-Disclosure Agreement (the \"Agreement\") is entered into on this <b>1st day of January, 2026</b> (the \"Effective Date\"), by and between:", body_style),
        Spacer(1, 10),
        Paragraph("<b>1. HOOLI INC.</b>, a corporation organized under the laws of Delaware, with its principal place of business at 100 Hooli Way, Mountain View, CA 94043 (\"Hooli\"), and", body_style),
        Spacer(1, 8),
        Paragraph("<b>2. PIED PIPER INC.</b>, a corporation organized under the laws of California, with its principal place of business at 5230 Newell Road, Palo Alto, CA 94301 (\"Recipient\").", body_style),
        Spacer(1, 10),
        Paragraph("Hooli and Recipient may collectively be referred to as the \"Parties\" or individually as a \"Party.\"", body_style),
        Spacer(1, 15),
        Paragraph("<b>1. Purpose</b><br/>The Parties wish to explore a potential business relationship in connection with high-density data compression technologies. In connection with this opportunity, each Party may disclose proprietary and confidential technical and business information (the \"Confidential Information\") to the other Party.", body_style),
        Spacer(1, 12),
        Paragraph("<b>2. Key Obligations</b><br/>Each Party agrees to hold all Confidential Information in strict confidence and to take all reasonable precautions to protect such information. The Recipient shall not disclose, publish, or disseminate the Disclosing Party's Confidential Information to any third party without prior written consent. The Recipient agrees to limit access to Confidential Information to those employees and contractors who need to know and who are bound by confidentiality obligations at least as protective as those herein.", body_style),
        Spacer(1, 12),
        Paragraph("<b>3. Expiry & Termination</b><br/>This Agreement shall govern disclosures made for a period of <b>three (3) years</b> from the Effective Date, unless terminated earlier by either party with 30 days written notice. The obligations of confidentiality shall survive for <b>five (5) years</b> following the termination or expiration of this Agreement.", body_style),
        Spacer(1, 12),
        Paragraph("<b>4. Governing Law</b><br/>This Agreement shall be governed by and construed in accordance with the laws of the State of California, without reference to conflict of laws principles.", body_style),
        Spacer(1, 30),
        
        # Signature block
        Table([
            [Paragraph("<b>HOOLI INC.</b><br/><br/>By: ____________________<br/>Name: Gavin Belson<br/>Title: CEO", body_style),
             Paragraph("<b>PIED PIPER INC.</b><br/><br/>By: ____________________<br/>Name: Richard Hendricks<br/>Title: CEO", body_style)]
        ], colWidths=[240, 240])
    ]
    
    build_pdf(filepath, story)
    print(f"Generated {filepath}")

def generate_contract_2():
    """Tyrell Corp Consulting Agreement."""
    filepath = "data/contracts/contract_2.pdf"
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ContractTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        alignment=0, # Left-aligned
        textColor=colors.HexColor('#0F172A')
    )
    
    body_style = ParagraphStyle(
        'ContractBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=13
    )
    
    story = [
        Paragraph("<b>CONSULTING SERVICES AGREEMENT</b>", title_style),
        Spacer(1, 15),
        Paragraph("This Agreement is dated <b>February 15, 2026</b>, and is made between:", body_style),
        Spacer(1, 10),
        Paragraph("<b>THE TYRELL CORPORATION</b>, located at Tyrell Pyramid, Sector 4, Los Angeles, CA (\"Client\"), and", body_style),
        Spacer(1, 5),
        Paragraph("<b>DR. ELDON TYRELL</b>, residing at Penthouse Suite, Tyrell Pyramid (\"Consultant\").", body_style),
        Spacer(1, 15),
        Paragraph("<b>1. Services:</b> Consultant shall provide expert research and development support for Nexus-series organic synthesis and replication architecture, specifically focusing on cognitive lifespan extension.", body_style),
        Spacer(1, 10),
        Paragraph("<b>2. Payment Terms & Value:</b> Client shall pay Consultant a flat consulting fee of <b>$250,000.00 USD</b> upon successful delivery of the Nexus-6 emotional matrix expansion protocols. Payment shall be made via wire transfer within 15 days of project milestones approval.", body_style),
        Spacer(1, 10),
        Paragraph("<b>3. Key Obligations:</b> Consultant shall maintain absolute confidentiality regarding Skynet-equivalent autonomous protocols. Consultant agrees that all intellectual property generated during the consulting term shall vest solely in Client.", body_style),
        Spacer(1, 10),
        Paragraph("<b>4. Termination:</b> Either party may terminate this Agreement immediately if the other party commits a material breach of the confidentiality clause, or otherwise by giving 60 days prior written notice to the other party.", body_style),
    ]
    
    build_pdf(filepath, story)
    print(f"Generated {filepath}")

def generate_low_quality_invoice():
    """Generates a low-quality, rotated, blurry invoice with handwriting."""
    filepath = "data/low_quality/low_quality_invoice.png"
    
    # 1. Create a clean image using PIL
    img = Image.new('RGB', (800, 1100), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw simple invoice layout
    # Headers
    draw.rectangle([20, 20, 780, 120], fill='#475569')
    draw.text((40, 40), "UMBRELLA CORPORATION", fill='white', font_size=32)
    draw.text((40, 85), "Raccoon City Labs & Research", fill='#CBD5E1', font_size=14)
    
    draw.text((500, 40), "INVOICE (LOW RES)", fill='white', font_size=20)
    draw.text((500, 70), "Invoice #: UMB-666-BAD", fill='white', font_size=12)
    draw.text((500, 90), "Date: 2026-02-13", fill='white', font_size=12)
    
    # Bill To
    draw.text((40, 150), "BILL TO:", fill='black', font_size=14)
    draw.text((40, 175), "Raccoon City Dept of Public Safety\nAttn: Chief Brian Irons\nCity Hall Annex", fill='black', font_size=12)
    
    # Grid table
    # Columns: Item, Qty, Price, Total
    headers = ["Item Description", "Qty", "Unit ($)", "Amount ($)"]
    col_x = [40, 450, 570, 680]
    y = 280
    
    # Table Header Line
    draw.line([40, y-5, 760, y-5], fill='black', width=2)
    for col, x in zip(headers, col_x):
        draw.text((x, y), col, fill='black', font_size=12)
    draw.line([40, y+20, 760, y+20], fill='black', width=1)
    
    # Item 1
    y += 30
    draw.text((col_x[0], y), "Mutagenic Strain T-Virus (Vial)", fill='black', font_size=11)
    draw.text((col_x[1], y), "2", fill='black', font_size=11)
    draw.text((col_x[2], y), "50,000.00", fill='black', font_size=11)
    draw.text((col_x[3], y), "100,000.00", fill='black', font_size=11)
    
    # Item 2 (Handwritten styled text)
    y += 30
    draw.text((col_x[0], y), "T-Virus Antidote / Vaccine (Urgent)", fill='black', font_size=11)
    draw.text((col_x[1], y), "1", fill='black', font_size=11)
    draw.text((col_x[2], y), "--", fill='black', font_size=11) # Unclear price
    draw.text((col_x[3], y), "Included", fill='black', font_size=11)
    
    draw.line([40, y+20, 760, y+20], fill='black', width=1)
    
    # Subtotal/Totals
    y += 30
    draw.text((col_x[2]-80, y), "Subtotal:", fill='black', font_size=12)
    draw.text((col_x[3], y), "100,000.00", fill='black', font_size=12)
    
    y += 25
    draw.text((col_x[2]-80, y), "Total Due:", fill='black', font_size=13)
    draw.text((col_x[3], y), "$100,000.00", fill='black', font_size=13)
    
    # Add simulated "handwritten notes" scribbled in red
    # To look like someone wrote on the physical paper
    draw.text((100, 500), "ATTN CHIEF IRONS:", fill='red', font_size=16)
    draw.text((100, 525), "PAY THIS FROM SECRET BUDGET ASAP!", fill='red', font_size=16)
    draw.text((100, 550), "DO NOT LOG IN MAIN SYSTEM", fill='red', font_size=16)
    
    # Draw a signature scribble
    draw.line([120, 620, 250, 600], fill='red', width=3)
    draw.line([140, 590, 200, 630], fill='red', width=2)
    draw.text((130, 630), "(B. Irons - approved)", fill='red', font_size=11)

    # 2. Simulate scan imperfections: Slight rotation, Blur, Noise
    # Rotate by 3.5 degrees (with expansion so nothing cuts off)
    rotated = img.rotate(3.5, expand=True, fillcolor='white')
    
    # Apply standard Gaussian Blur to simulate poor scan / low resolution
    blurred = rotated.filter(ImageFilter.GaussianBlur(radius=1.2))
    
    # Save the low-quality image
    blurred.save(filepath, "PNG")
    print(f"Generated low-quality document at {filepath}")

def generate_all():
    print("Generating sample documents for demo mode...")
    generate_invoice_1()
    generate_invoice_2()
    generate_delivery_note_1()
    generate_delivery_note_2()
    generate_contract_1()
    generate_contract_2()
    generate_low_quality_invoice()
    print("All sample documents generated successfully!")

if __name__ == "__main__":
    generate_all()
