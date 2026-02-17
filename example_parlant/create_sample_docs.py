"""
Create Sample Hospital Documents for Testing RAG System
This script creates sample PDF documents to test the RAG functionality
"""

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.units import inch
except ImportError:
    print("Please install reportlab: pip install reportlab")
    exit(1)


def create_discharge_policy_pdf():
    """Create a sample Discharge Policy PDF"""
    filename = "sample_discharge_policy.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph("<b>Hospital Discharge Policy</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Content
    content = [
        "<b>1. Discharge Planning Process</b>",
        "Discharge planning must begin within 24 hours of patient admission. "
        "The interdisciplinary team will assess patient needs and develop a comprehensive discharge plan.",
        "",
        "<b>2. Physician Requirements</b>",
        "The attending physician must complete a discharge summary within 24 hours of discharge. "
        "This includes final diagnosis, treatment provided, medications prescribed, and follow-up instructions.",
        "",
        "<b>3. Patient Education</b>",
        "All patients must receive written discharge instructions including: medication schedule, "
        "activity restrictions, dietary guidelines, wound care if applicable, and warning signs requiring medical attention.",
        "",
        "<b>4. Medication Reconciliation</b>",
        "A complete medication reconciliation must be performed before discharge. "
        "Patients must receive a written list of all medications with dosage and frequency.",
        "",
        "<b>5. Follow-up Appointments</b>",
        "Follow-up appointments must be scheduled before discharge. "
        "Patients should have a follow-up within 7-14 days depending on condition severity.",
        "",
        "<b>6. Transportation</b>",
        "Patients must have arranged transportation home. "
        "Hospital staff will verify transportation arrangements before discharge.",
        "",
        "<b>7. Discharge Criteria</b>",
        "Patients must meet the following criteria: stable vital signs for 24 hours, "
        "adequate pain control with oral medications, ability to perform activities of daily living or "
        "appropriate support arranged, and understanding of discharge instructions.",
    ]
    
    for text in content:
        if text:
            p = Paragraph(text, styles['Normal'])
            story.append(p)
            story.append(Spacer(1, 0.15*inch))
    
    doc.build(story)
    print(f"✓ Created: {filename}")
    return filename


def create_treatment_guidelines_pdf():
    """Create a sample Treatment Guidelines PDF"""
    filename = "sample_treatment_guidelines.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph("<b>General Treatment Guidelines</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Content
    content = [
        "<b>Emergency Department Triage</b>",
        "All patients arriving at the emergency department must be triaged within 15 minutes. "
        "Triage categories are: Critical (immediate), Emergent (15 min), Urgent (30 min), "
        "Semi-urgent (60 min), and Non-urgent (120 min).",
        "",
        "<b>Pain Management Protocol</b>",
        "Pain assessment must be performed on all patients using a standardized scale (0-10). "
        "Reassessment is required within 30 minutes of pain medication administration. "
        "Non-pharmacological interventions should be considered first for mild pain (1-3).",
        "",
        "<b>Infection Control Procedures</b>",
        "Hand hygiene must be performed before and after patient contact. "
        "Personal protective equipment (PPE) is required for contact with bodily fluids. "
        "Isolation precautions must be implemented within 2 hours of identification.",
        "",
        "<b>Vital Signs Monitoring</b>",
        "Standard vital signs include: temperature, pulse, respiration, blood pressure, and oxygen saturation. "
        "Frequency depends on patient acuity: Critical every 15 min, Acute every 4 hours, Stable every 8 hours.",
        "",
        "<b>Documentation Requirements</b>",
        "All patient interactions must be documented in real-time. "
        "Documentation must include assessment findings, interventions performed, "
        "patient response, and any communication with physicians.",
        "",
        "<b>Patient Consent</b>",
        "Informed consent is required for all procedures and treatments. "
        "Consent must be documented and include explanation of risks, benefits, and alternatives.",
    ]
    
    for text in content:
        if text:
            p = Paragraph(text, styles['Normal'])
            story.append(p)
            story.append(Spacer(1, 0.15*inch))
    
    doc.build(story)
    print(f"✓ Created: {filename}")
    return filename


def create_visitor_policy_pdf():
    """Create a sample Visitor Policy PDF"""
    filename = "sample_visitor_policy.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph("<b>Hospital Visitor Policy</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Content
    content = [
        "<b>General Visiting Hours</b>",
        "Regular visiting hours are from 10:00 AM to 8:00 PM daily. "
        "Intensive Care Units have restricted hours from 12:00 PM to 2:00 PM and 6:00 PM to 8:00 PM.",
        "",
        "<b>Number of Visitors</b>",
        "Maximum two visitors per patient at a time in general wards. "
        "ICU allows one visitor at a time. Pediatric units allow parent/guardian to stay overnight.",
        "",
        "<b>Visitor Requirements</b>",
        "All visitors must check in at the reception desk and obtain a visitor badge. "
        "Valid photo identification is required. Visitors must be 12 years or older except for pediatric units.",
        "",
        "<b>Health Screening</b>",
        "Visitors showing symptoms of illness (fever, cough, cold) should not visit. "
        "Hand sanitization is required upon entry and exit of patient rooms.",
        "",
        "<b>Restricted Areas</b>",
        "Operating rooms, procedure rooms, and sterile areas are restricted to authorized personnel only. "
        "Emergency department has limited visiting to maintain patient privacy and workflow.",
    ]
    
    for text in content:
        if text:
            p = Paragraph(text, styles['Normal'])
            story.append(p)
            story.append(Spacer(1, 0.15*inch))
    
    doc.build(story)
    print(f"✓ Created: {filename}")
    return filename


if __name__ == "__main__":
    print("=" * 60)
    print("Creating Sample Hospital Document PDFs")
    print("=" * 60)
    print()
    
    files = []
    files.append(create_discharge_policy_pdf())
    files.append(create_treatment_guidelines_pdf())
    files.append(create_visitor_policy_pdf())
    
    print()
    print("=" * 60)
    print("✓ All sample PDFs created successfully!")
    print("=" * 60)
    print()
    print("📤 Upload these documents using:")
    for f in files:
        doc_name = f.replace("sample_", "").replace(".pdf", "").replace("_", " ").title()
        print(f'   python admin_upload.py "{f}" "{doc_name}"')
    print()
