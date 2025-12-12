from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter

def generate_report_excel(invoices, start_date, end_date):
    wb = Workbook()
    ws = wb.active
    ws.title = 'تقرير المبيعات'
    ws.sheet_view.rightToLeft = True
    
    header_font = Font(bold=True, size=14)
    header_fill = PatternFill(start_color='2c3e50', end_color='2c3e50', fill_type='solid')
    header_font_white = Font(bold=True, size=11, color='FFFFFF')
    
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    ws.merge_cells('A1:F1')
    ws['A1'] = 'مكتبة اية - تقرير المبيعات'
    ws['A1'].font = header_font
    ws['A1'].alignment = Alignment(horizontal='center')
    
    ws.merge_cells('A2:F2')
    ws['A2'] = f'الفترة: {start_date} إلى {end_date}'
    ws['A2'].alignment = Alignment(horizontal='center')
    
    total_sales = sum(inv.total for inv in invoices)
    total_profit = sum(inv.profit for inv in invoices)
    
    ws['A4'] = 'إجمالي المبيعات:'
    ws['B4'] = round(total_sales, 2)
    ws['C4'] = 'إجمالي الربح:'
    ws['D4'] = round(total_profit, 2)
    ws['E4'] = 'عدد الفواتير:'
    ws['F4'] = len(invoices)
    
    headers = ['رقم الفاتورة', 'التاريخ', 'اسم العميل', 'الإجمالي', 'الخصم', 'الربح']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=6, column=col, value=header)
        cell.font = header_font_white
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border
    
    for row, inv in enumerate(invoices, 7):
        ws.cell(row=row, column=1, value=inv.invoice_number).border = thin_border
        ws.cell(row=row, column=2, value=inv.created_at.strftime('%Y-%m-%d %H:%M')).border = thin_border
        ws.cell(row=row, column=3, value=inv.customer_name or '-').border = thin_border
        ws.cell(row=row, column=4, value=round(inv.total, 2)).border = thin_border
        ws.cell(row=row, column=5, value=round(inv.global_discount_amount, 2)).border = thin_border
        ws.cell(row=row, column=6, value=round(inv.profit, 2)).border = thin_border
    
    ws.column_dimensions['A'].width = 18
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 12
    
    ws_items = wb.create_sheet('تفاصيل المبيعات')
    ws_items.sheet_view.rightToLeft = True
    
    item_headers = ['رقم الفاتورة', 'اسم الكتاب', 'الكمية', 'سعر الوحدة', 'الخصم', 'الإجمالي']
    for col, header in enumerate(item_headers, 1):
        cell = ws_items.cell(row=1, column=col, value=header)
        cell.font = header_font_white
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border
    
    row_num = 2
    for inv in invoices:
        for item in inv.items:
            ws_items.cell(row=row_num, column=1, value=inv.invoice_number).border = thin_border
            ws_items.cell(row=row_num, column=2, value=item.book.name if item.book else '').border = thin_border
            ws_items.cell(row=row_num, column=3, value=item.quantity).border = thin_border
            ws_items.cell(row=row_num, column=4, value=round(item.unit_price, 2)).border = thin_border
            ws_items.cell(row=row_num, column=5, value=round(item.discount_amount, 2)).border = thin_border
            ws_items.cell(row=row_num, column=6, value=round(item.total_after_discount, 2)).border = thin_border
            row_num += 1
    
    ws_items.column_dimensions['A'].width = 18
    ws_items.column_dimensions['B'].width = 30
    ws_items.column_dimensions['C'].width = 10
    ws_items.column_dimensions['D'].width = 12
    ws_items.column_dimensions['E'].width = 10
    ws_items.column_dimensions['F'].width = 12
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
