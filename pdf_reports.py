from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.pdfgen import canvas
from datetime import datetime
import os

def create_rental_agreement_pdf(rental, customer, bike, filename="rental_agreement.pdf"):
    """Generate a PDF rental agreement"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    story.append(Paragraph("<b>MOTORCYCLE RENTAL AGREEMENT</b>", styles['Title']))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Sydney Motorbikes", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))
    
    data = [
        ['Rental Details', ''],
        ['Rental ID:', str(rental.id)],
        ['Start Date:', str(rental.start_date)],
        ['End Date:', str(rental.end_date)],
        ['Daily Rate:', f'${rental.daily_rate:.2f}'],
        ['Total Amount:', f'${rental.total_amount:.2f}'],
        ['Deposit:', f'${rental.deposit_amount:.2f}' if rental.deposit_amount else 'N/A'],
        ['', ''],
        ['Customer Details', ''],
        ['Name:', f'{customer.first_name} {customer.last_name}'],
        ['Email:', customer.email or 'N/A'],
        ['Phone:', customer.phone or 'N/A'],
        ['License:', customer.license_number or 'N/A'],
        ['', ''],
        ['Vehicle Details', ''],
        ['Make/Model:', f'{bike.make} {bike.model}'],
        ['Registration:', bike.rego],
        ['VIN:', bike.vin],
        ['Odometer:', f'{rental.odometer_start} km' if rental.odometer_start else 'N/A'],
    ]
    
    t = Table(data, colWidths=[2*inch, 4*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 8), (-1, 8), colors.lightgrey),
        ('BACKGROUND', (0, 14), (-1, 14), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(t)
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(f"<i>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</i>", styles['Normal']))
    
    doc.build(story)
    return filename


def create_invoice_pdf(payment, customer, rental, filename="invoice.pdf"):
    """Generate a PDF invoice"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    story.append(Paragraph("<b>INVOICE</b>", styles['Title']))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Sydney Motorbikes", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))
    
    data = [
        ['Invoice Details', ''],
        ['Invoice/Payment ID:', str(payment.id)],
        ['Date:', str(payment.payment_date)],
        ['', ''],
        ['Bill To:', ''],
        ['Customer:', f'{customer.first_name} {customer.last_name}'],
        ['Email:', customer.email or 'N/A'],
        ['Phone:', customer.phone or 'N/A'],
        ['', ''],
        ['Payment Details', ''],
        ['Type:', payment.payment_type],
        ['Method:', payment.payment_method],
        ['Amount:', f'${payment.amount:.2f}'],
        ['Reference:', payment.reference or 'N/A'],
    ]
    
    if rental:
        data.append(['', ''])
        data.append(['Related Rental', ''])
        data.append(['Rental ID:', str(rental.id)])
        data.append(['Period:', f'{rental.start_date} to {rental.end_date}'])
    
    t = Table(data, colWidths=[2*inch, 4*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 3), (-1, 3), colors.lightgrey),
        ('BACKGROUND', (0, 8), (-1, 8), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(t)
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(f"<i>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</i>", styles['Normal']))
    
    doc.build(story)
    return filename


def create_service_report_pdf(service, bike, filename="service_report.pdf"):
    """Generate a PDF service report"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    story.append(Paragraph("<b>SERVICE REPORT</b>", styles['Title']))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Sydney Motorbikes", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))
    
    data = [
        ['Vehicle Information', ''],
        ['Make/Model:', f'{bike.make} {bike.model}'],
        ['Registration:', bike.rego],
        ['VIN:', bike.vin],
        ['', ''],
        ['Service Details', ''],
        ['Service Date:', str(service.service_date)],
        ['Service Type:', service.service_type],
        ['Odometer:', f'{service.odometer_reading} km' if service.odometer_reading else 'N/A'],
        ['Cost:', f'${service.cost:.2f}' if service.cost else 'N/A'],
        ['Mechanic:', service.mechanic_name or 'N/A'],
        ['', ''],
        ['Next Service', ''],
        ['Due Date:', str(service.next_service_due) if service.next_service_due else 'N/A'],
        ['Due KM:', f'{service.next_service_km} km' if service.next_service_km else 'N/A'],
    ]
    
    t = Table(data, colWidths=[2*inch, 4*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 4), (-1, 4), colors.lightgrey),
        ('BACKGROUND', (0, 11), (-1, 11), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(t)
    
    if service.description:
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("<b>Description:</b>", styles['Heading3']))
        story.append(Paragraph(service.description, styles['Normal']))
    
    if service.parts_replaced:
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("<b>Parts Replaced:</b>", styles['Heading3']))
        story.append(Paragraph(service.parts_replaced, styles['Normal']))
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(f"<i>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</i>", styles['Normal']))
    
    doc.build(story)
    return filename
