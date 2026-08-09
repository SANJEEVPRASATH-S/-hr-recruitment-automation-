"""
utils/pdf_generator.py
------------------------
Generates a personalized, professional offer letter as a PDF for a
candidate, using ReportLab (pure-Python, no external system dependencies
-- reliable for both local runs and cloud deployment).
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_CENTER
from datetime import datetime

OFFER_LETTERS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "offer_letters")


def generate_offer_letter_pdf(candidate, company_name, company_address, hr_name, hr_title):
    """
    Builds a personalized offer letter PDF for the given candidate row.
    Returns the absolute file path of the generated PDF.
    """
    os.makedirs(OFFER_LETTERS_DIR, exist_ok=True)
    safe_name = candidate["full_name"].replace(" ", "_")
    filename = f"Offer_Letter_{safe_name}_{candidate['id']}.pdf"
    filepath = os.path.join(OFFER_LETTERS_DIR, filename)

    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        topMargin=25 * mm, bottomMargin=25 * mm, leftMargin=25 * mm, rightMargin=25 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CompanyTitle", parent=styles["Title"], fontSize=20, spaceAfter=2, alignment=TA_CENTER)
    sub_style = ParagraphStyle("CompanySub", parent=styles["Normal"], fontSize=10, textColor=colors.grey, alignment=TA_CENTER, spaceAfter=14)
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=11, leading=17, spaceAfter=12)
    heading_style = ParagraphStyle("Heading", parent=styles["Normal"], fontSize=12, leading=16, spaceAfter=6, textColor=colors.HexColor("#1a2b4c"))

    elements = []
    elements.append(Paragraph(company_name, title_style))
    elements.append(Paragraph(company_address, sub_style))
    elements.append(Spacer(1, 6))

    elements.append(Paragraph(f"Date: {datetime.now().strftime('%d %B %Y')}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph(f"Dear {candidate['full_name']},", body_style))
    elements.append(Paragraph("Subject: Offer of Employment", heading_style))

    intro = (
        f"We are pleased to offer you the position of <b>{candidate['job_role']}</b> at "
        f"{company_name}. This offer is extended in recognition of your skills, "
        f"experience, and performance throughout our selection process. We are confident "
        f"that you will be a valuable addition to our team."
    )
    elements.append(Paragraph(intro, body_style))

    # Offer details table
    data = [
        ["Candidate Name", candidate["full_name"]],
        ["Position Offered", candidate["job_role"]],
        ["Date of Joining", candidate["joining_date"]],
        ["Contact Email", candidate["email"]],
        ["Contact Number", candidate["phone"]],
    ]
    table = Table(data, colWidths=[55 * mm, 95 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef1f8")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1a2b4c")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10.5),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#c7cfe2")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    elements.append(Spacer(1, 6))
    elements.append(table)
    elements.append(Spacer(1, 14))

    closing = (
        "Please review this offer and confirm your acceptance by replying to our email "
        "at your earliest convenience. Should you have any questions regarding the terms "
        "of this offer, please do not hesitate to reach out to the HR department."
    )
    elements.append(Paragraph(closing, body_style))

    congrats = "We look forward to welcoming you to our team and are excited about the contributions you will make."
    elements.append(Paragraph(congrats, body_style))

    elements.append(Spacer(1, 18))
    elements.append(Paragraph("Warm regards,", styles["Normal"]))
    elements.append(Spacer(1, 24))
    elements.append(Paragraph(f"<b>{hr_name}</b>", styles["Normal"]))
    elements.append(Paragraph(hr_title, styles["Normal"]))
    elements.append(Paragraph(company_name, styles["Normal"]))

    doc.build(elements)
    return filepath
