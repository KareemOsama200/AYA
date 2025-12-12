from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
import arabic_reshaper
from bidi.algorithm import get_display
import os

def reshape_arabic(text):
    if not text:
        return ''
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)

def generate_invoice_pdf(invoice):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm)
    
    styles = getSampleStyleSheet()
    
    arabic_style = ParagraphStyle(
        'Arabic',
        parent=styles['Normal'],
        alignment=TA_RIGHT,
        fontSize=12,
        leading=16
    )
    
    title_style = ParagraphStyle(
        'ArabicTitle',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        fontSize=18,
        leading=24
    )
    
    elements = []
    
    store_name = reshape_arabic('مكتبة اية')
    elements.append(Paragraph(store_name, title_style))
    elements.append(Spacer(1, 10*mm))
    
    invoice_info = [
        [reshape_arabic(invoice.invoice_number), reshape_arabic('رقم الفاتورة:')],
        [invoice.created_at.strftime('%Y-%m-%d %H:%M'), reshape_arabic('التاريخ:')],
        [reshape_arabic(invoice.user.full_name if invoice.user else ''), reshape_arabic('الكاشير:')],
    ]
    
    if invoice.customer_name:
        invoice_info.append([reshape_arabic(invoice.customer_name), reshape_arabic('اسم العميل:')])
    
    info_table = Table(invoice_info, colWidths=[100*mm, 60*mm])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 10*mm))
    
    header = [
        reshape_arabic('الإجمالي'),
        reshape_arabic('الخصم'),
        reshape_arabic('السعر'),
        reshape_arabic('الكمية'),
        reshape_arabic('اسم الكتاب'),
    ]
    
    items_data = [header]
    for item in invoice.items:
        row = [
            f'{item.total_after_discount:.2f}',
            f'{item.discount_amount:.2f}',
            f'{item.unit_price:.2f}',
            str(item.quantity),
            reshape_arabic(item.book.name if item.book else ''),
        ]
        items_data.append(row)
    
    items_table = Table(items_data, colWidths=[30*mm, 25*mm, 25*mm, 20*mm, 70*mm])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (-1, 0), (-1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 10*mm))
    
    totals_data = [
        [f'{invoice.subtotal:.2f}', reshape_arabic('الإجمالي الفرعي:')],
    ]
    
    if invoice.global_discount_amount > 0:
        totals_data.append([f'{invoice.global_discount_amount:.2f}', reshape_arabic('الخصم الكلي:')])
    
    if invoice.tax_amount > 0:
        totals_data.append([f'{invoice.tax_amount:.2f}', reshape_arabic('الضريبة:')])
    
    totals_data.append([f'{invoice.total:.2f}', reshape_arabic('المجموع النهائي:')])
    
    totals_table = Table(totals_data, colWidths=[50*mm, 50*mm])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LINEABOVE', (0, -1), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
    ]))
    
    totals_container = Table([[totals_table]], colWidths=[170*mm])
    totals_container.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
    ]))
    elements.append(totals_container)
    
    elements.append(Spacer(1, 15*mm))
    thank_you = reshape_arabic('شكراً لزيارتكم مكتبة اية')
    elements.append(Paragraph(thank_you, ParagraphStyle('Thanks', alignment=TA_CENTER, fontSize=14)))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def generate_report_pdf(invoices, start_date, end_date):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=20*mm, bottomMargin=20*mm)
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ArabicTitle',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        fontSize=16,
        leading=20
    )
    
    elements = []
    
    store_name = reshape_arabic('مكتبة اية - تقرير المبيعات')
    elements.append(Paragraph(store_name, title_style))
    elements.append(Spacer(1, 5*mm))
    
    date_range = f'{start_date} - {end_date}'
    elements.append(Paragraph(date_range, ParagraphStyle('DateRange', alignment=TA_CENTER, fontSize=12)))
    elements.append(Spacer(1, 10*mm))
    
    total_sales = sum(inv.total for inv in invoices)
    total_profit = sum(inv.profit for inv in invoices)
    
    summary_data = [
        [f'{total_sales:.2f}', reshape_arabic('إجمالي المبيعات:')],
        [f'{total_profit:.2f}', reshape_arabic('إجمالي الربح:')],
        [str(len(invoices)), reshape_arabic('عدد الفواتير:')],
    ]
    
    summary_table = Table(summary_data, colWidths=[60*mm, 60*mm])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
        ('BOX', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    summary_container = Table([[summary_table]], colWidths=[180*mm])
    summary_container.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elements.append(summary_container)
    elements.append(Spacer(1, 10*mm))
    
    header = [
        reshape_arabic('الربح'),
        reshape_arabic('المجموع'),
        reshape_arabic('التاريخ'),
        reshape_arabic('رقم الفاتورة'),
    ]
    
    invoices_data = [header]
    for inv in invoices[:50]:
        row = [
            f'{inv.profit:.2f}',
            f'{inv.total:.2f}',
            inv.created_at.strftime('%Y-%m-%d %H:%M'),
            reshape_arabic(inv.invoice_number),
        ]
        invoices_data.append(row)
    
    invoices_table = Table(invoices_data, colWidths=[35*mm, 35*mm, 50*mm, 60*mm])
    invoices_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
    ]))
    elements.append(invoices_table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
