from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from io import BytesIO
from datetime import datetime

class PDFService:
    @staticmethod
    def generate_payment_statement(client_name: str, property_data: dict, payments: list) -> BytesIO:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.75*inch, leftMargin=0.75*inch, topMargin=1*inch, bottomMargin=0.75*inch)
        
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#8B1538'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#4A0E2A'),
            spaceAfter=12
        )
        
        story.append(Paragraph("AMBER DEVELOPMENTS", title_style))
        story.append(Paragraph("Payment Statement", heading_style))
        story.append(Spacer(1, 0.3*inch))
        
        info_data = [
            ['Client Name:', client_name],
            ['Property:', property_data.get('unit', 'N/A')],
            ['Total Price:', f"${property_data.get('total_price', 0):,.2f}"],
            ['Paid Amount:', f"${property_data.get('paid_amount', 0):,.2f}"],
            ['Balance:', f"${property_data.get('balance', 0):,.2f}"],
            ['Statement Date:', datetime.now().strftime('%B %d, %Y')]
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F5F5F4')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1C1917')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D4AF37'))
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 0.4*inch))
        story.append(Paragraph("Payment History", heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        payment_data = [['Date', 'Installment #', 'Amount', 'Status']]
        for payment in payments:
            payment_data.append([
                payment.get('date', 'N/A'),
                str(payment.get('installment_number', '-')),
                f"${payment.get('amount', 0):,.2f}",
                payment.get('status', 'N/A').upper()
            ])
        
        payment_table = Table(payment_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        payment_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B1538')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#D4AF37')),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8)
        ]))
        
        story.append(payment_table)
        story.append(Spacer(1, 0.5*inch))
        
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#57534E'),
            alignment=TA_CENTER
        )
        story.append(Paragraph("Thank you for choosing Amber Developments", footer_style))
        story.append(Paragraph("Premium Real Estate Solutions", footer_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer

pdf_service = PDFService()
