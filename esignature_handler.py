import os
import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from datetime import datetime, timedelta
import hashlib
import secrets
from database import get_db, close_db, SigningToken

def generate_signing_token(rental_id, db_session):
    """Generate a unique signing token for a rental and store it in database"""
    secret = secrets.token_urlsafe(32)
    token = hashlib.sha256(f"{rental_id}_{secret}_{datetime.now()}".encode()).hexdigest()
    
    # Token expires in 7 days
    expires_at = datetime.now() + timedelta(days=7)
    
    # Store token in database
    signing_token = SigningToken(
        rental_id=rental_id,
        token=token,
        used=False,
        expires_at=expires_at
    )
    db_session.add(signing_token)
    db_session.commit()
    
    return token

def validate_signing_token(rental_id, token, db_session):
    """Validate a signing token and mark as used if valid"""
    signing_token = db_session.query(SigningToken).filter(
        SigningToken.rental_id == rental_id,
        SigningToken.token == token
    ).first()
    
    if not signing_token:
        return False, "Invalid signing link"
    
    if signing_token.used:
        return False, "This signing link has already been used"
    
    if signing_token.expires_at < datetime.now():
        return False, "This signing link has expired"
    
    return True, signing_token

def mark_token_used(signing_token, db_session):
    """Mark a signing token as used"""
    signing_token.used = True
    signing_token.used_at = datetime.now()
    db_session.commit()

def generate_signing_url(rental_id, db_session):
    """Generate the signing URL for a rental agreement"""
    token = generate_signing_token(rental_id, db_session)
    base_url = os.getenv("REPLIT_DOMAINS", "").split(",")[0] if os.getenv("REPLIT_DOMAINS") else "localhost:5000"
    if not base_url.startswith("http"):
        base_url = f"https://{base_url}" if "replit" in base_url else f"http://{base_url}"
    # Streamlit multi-page apps use the page name from the filename
    return f"{base_url}/Sign_Agreement?rental_id={rental_id}&token={token}", token

def generate_rental_agreement_pdf(rental_data, customer_data, bike_data, output_path):
    """
    Generate a pre-filled rental agreement PDF with hire dates
    Uses the Sydney Motorbikes Terms & Conditions template
    """
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                           topMargin=0.5*inch, bottomMargin=0.5*inch,
                           leftMargin=0.75*inch, rightMargin=0.75*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor='#2c3e50',
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor='#2c3e50',
        spaceAfter=6,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=10,
        textColor='#333333',
        spaceAfter=6,
        alignment=TA_LEFT
    )
    
    story = []
    
    # Header
    story.append(Paragraph("SYDNEY MOTORBIKES — ABN: 79 580 956 804", title_style))
    story.append(Paragraph("Scooter & E-Bike Hire Agreement", heading_style))
    story.append(Paragraph("Business Address: 2/65 Denman Avenue, Wiley Park NSW 2195", body_style))
    story.append(Paragraph("Email: info@sydneymotorbikes.au", body_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Pre-filled Rental Information
    story.append(Paragraph("<b>RENTAL AGREEMENT DETAILS</b>", heading_style))
    story.append(Paragraph(f"<b>Customer Name:</b> {customer_data['first_name']} {customer_data['last_name']}", body_style))
    story.append(Paragraph(f"<b>Vehicle:</b> {bike_data['make']} {bike_data['model']} ({bike_data['rego']})", body_style))
    story.append(Paragraph(f"<b>Hire Start Date:</b> {rental_data['start_date']}", body_style))
    story.append(Paragraph(f"<b>Hire End Date:</b> {rental_data['end_date']}", body_style))
    story.append(Paragraph(f"<b>Daily Rate:</b> ${rental_data['daily_rate']:.2f}", body_style))
    story.append(Paragraph(f"<b>Total Amount:</b> ${rental_data['total_amount']:.2f}", body_style))
    story.append(Paragraph(f"<b>Deposit:</b> ${rental_data.get('deposit_amount', 0):.2f}", body_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Agreement Terms (from the uploaded template)
    terms = [
        ("1. Purpose", "This agreement sets out the conditions under which Sydney Motorbikes ('the Owner') rents scooters and e-bikes to the hirer ('the Customer'). The Customer accepts these terms upon signing or electronically confirming the hire form."),
        
        ("2. Hire Period", "The hire period begins when the vehicle is collected and ends when it is returned and accepted by Sydney Motorbikes staff. Extensions must be approved before the original return time. Daily or weekly rates apply as quoted; partial-day use may still be charged as a full day."),
        
        ("3. Payments & Bond", "A refundable bond may be required before hire. Hire fees, bond and any additional charges must be paid in advance. Bonds are returned once the vehicle is inspected and found undamaged. Outstanding balances, fines or damages may be deducted from the bond."),
        
        ("4. Condition of Vehicle", "Vehicles are provided in clean and roadworthy condition. The Customer must inspect the vehicle and note any pre-existing damage before leaving. The Customer must return the vehicle in the same condition, allowing for fair wear and tear."),
        
        ("5. Use of Vehicle", "The vehicle must not be used for racing, off-road, unlawful activity, by unlisted drivers, under influence of alcohol/drugs, or to carry passengers or loads beyond legal limits. Helmets are mandatory."),
        
        ("6. Loss, Damage & Liability", "The Customer is liable for all loss or damage to the vehicle, accessories, tyres, and equipment during the hire period. In the event of accident, theft, or mechanical issue, contact Sydney Motorbikes immediately and provide a police report number if required. The Owner is not liable for personal injury or property loss."),
        
        ("7. Maintenance & Breakdowns", "Basic maintenance (oil, tyres, chain tension) is managed by Sydney Motorbikes. If a breakdown occurs through no fault of the Customer, repair or replacement will be arranged. Misuse-related faults or flat tyres may incur a call-out charge."),
        
        ("8. Fines & Penalties", "The Customer is responsible for all traffic, toll, parking or infringement notices incurred during the hire. Administrative fees may apply if the Owner receives penalty notices."),
        
        ("9. Cancellations & Refunds", "Cancellations made before collection may incur a handling fee. No refund applies for early returns. Bond refunds are processed within 3–5 business days after return inspection."),
        
        ("10. Insurance", "Sydney Motorbikes maintains Compulsory Third Party (CTP) insurance for all registered vehicles as required under NSW law. CTP insurance covers personal injury to other people involved in an accident caused by the vehicle. CTP does not cover the rider's own injuries, any property damage, or provide cover if the rider is at fault. Sydney Motorbikes also provides Third Party Property Damage insurance, which covers damage to other people's property only. This insurance does not cover damage to the hired vehicle itself or the Customer's personal belongings. If the rider is at fault, an insurance excess fee of AUD $2,750 will apply. If the hired vehicle is lost, stolen, or not returned, the Customer must pay AUD $2,750 towards the cost of replacement. Sydney Motorbikes does not list individual riders on its insurance policy. The Customer acknowledges full financial responsibility for any loss, theft, or damage not covered by insurance."),
        
        ("11. Data & Privacy", "Customer information is collected solely for hire management and will not be shared except as required by law or insurance claims."),
        
        ("12. Governing Law", "This agreement is governed by the laws of New South Wales, Australia. Disputes will be handled in NSW courts or tribunals."),
        
        ("13. Acknowledgement", "By hiring from Sydney Motorbikes, the Customer confirms they hold a valid licence, understand safety requirements, and agree to pay all applicable fees, charges, and penalties."),
    ]
    
    for title, content in terms:
        story.append(Paragraph(f"<b>{title}</b>", heading_style))
        story.append(Paragraph(content, body_style))
        story.append(Spacer(1, 0.1*inch))
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("<b>AGREEMENT SIGNATURE</b>", heading_style))
    story.append(Paragraph(f"Customer Name: {customer_data['first_name']} {customer_data['last_name']}", body_style))
    story.append(Paragraph(f"Date: {rental_data['start_date']}", body_style))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Customer Signature: _______________________________", body_style))
    story.append(Spacer(1, 0.5*inch))
    
    # Footer
    story.append(Paragraph("<i>Sydney Motorbikes | ABN: 79 580 956 804 | 2/65 Denman Avenue, Wiley Park NSW 2195 | info@sydneymotorbikes.au</i>", 
                          ParagraphStyle('Footer', parent=body_style, fontSize=8, alignment=TA_CENTER)))
    
    doc.build(story)
    return output_path
