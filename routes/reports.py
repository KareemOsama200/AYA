from flask import Blueprint, render_template, request, make_response
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from sqlalchemy import func
from models import Book, Invoice, InvoiceItem
from extensions import db
from utils.excel_generator import generate_report_excel
from utils.pdf_generator import generate_report_pdf
from functools import wraps

reports_bp = Blueprint('reports', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.can_view_reports():
            from flask import flash, redirect, url_for
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@reports_bp.route('/reports')
@login_required
@admin_required
def index():
    today = datetime.utcnow().date()
    start_date = request.args.get('start_date', today.strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', today.strftime('%Y-%m-%d'))
    category = request.args.get('category', '')
    
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    except:
        start = datetime.combine(today, datetime.min.time())
        end = start + timedelta(days=1)
    
    query = Invoice.query.filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    )
    
    invoices = query.order_by(Invoice.created_at.desc()).all()
    
    total_sales = sum(inv.total for inv in invoices)
    total_profit = sum(inv.profit for inv in invoices)
    total_items = sum(sum(item.quantity for item in inv.items) for inv in invoices)
    
    sales_by_category = db.session.query(
        Book.category,
        func.sum(InvoiceItem.quantity).label('quantity'),
        func.sum(InvoiceItem.total_after_discount).label('total')
    ).join(InvoiceItem).join(Invoice).filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    ).group_by(Book.category).all()
    
    top_books = db.session.query(
        Book.name,
        Book.category,
        func.sum(InvoiceItem.quantity).label('quantity'),
        func.sum(InvoiceItem.total_after_discount).label('total')
    ).join(InvoiceItem).join(Invoice).filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    ).group_by(Book.id).order_by(func.sum(InvoiceItem.quantity).desc()).limit(10).all()
    
    categories = db.session.query(Book.category).distinct().all()
    categories = [c[0] for c in categories]
    
    return render_template('reports/index.html',
        invoices=invoices,
        total_sales=total_sales,
        total_profit=total_profit,
        total_items=total_items,
        sales_by_category=sales_by_category,
        top_books=top_books,
        categories=categories,
        start_date=start_date,
        end_date=end_date,
        selected_category=category
    )

@reports_bp.route('/reports/export/excel')
@login_required
@admin_required
def export_excel():
    today = datetime.utcnow().date()
    start_date = request.args.get('start_date', today.strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', today.strftime('%Y-%m-%d'))
    
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    except:
        start = datetime.combine(today, datetime.min.time())
        end = start + timedelta(days=1)
    
    invoices = Invoice.query.filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    ).order_by(Invoice.created_at.desc()).all()
    
    excel_content = generate_report_excel(invoices, start_date, end_date)
    
    response = make_response(excel_content)
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    response.headers['Content-Disposition'] = f'attachment; filename=report_{start_date}_to_{end_date}.xlsx'
    
    return response

@reports_bp.route('/reports/export/pdf')
@login_required
@admin_required
def export_pdf():
    today = datetime.utcnow().date()
    start_date = request.args.get('start_date', today.strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', today.strftime('%Y-%m-%d'))
    
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    except:
        start = datetime.combine(today, datetime.min.time())
        end = start + timedelta(days=1)
    
    invoices = Invoice.query.filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    ).order_by(Invoice.created_at.desc()).all()
    
    pdf_content = generate_report_pdf(invoices, start_date, end_date)
    
    response = make_response(pdf_content)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=report_{start_date}_to_{end_date}.pdf'
    
    return response
