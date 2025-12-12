from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from sqlalchemy import func
from models import Book, Invoice, InvoiceItem
from extensions import db

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    today = datetime.utcnow().date()
    start_date = request.args.get('start_date', today.strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', today.strftime('%Y-%m-%d'))
    
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    except:
        start = datetime.combine(today, datetime.min.time())
        end = start + timedelta(days=1)
    
    today_start = datetime.combine(today, datetime.min.time())
    today_end = today_start + timedelta(days=1)
    
    today_invoices = Invoice.query.filter(
        Invoice.created_at >= today_start,
        Invoice.created_at < today_end
    ).all()
    
    today_income = sum(inv.total for inv in today_invoices)
    today_books_sold = sum(
        sum(item.quantity for item in inv.items) 
        for inv in today_invoices
    )
    
    period_invoices = Invoice.query.filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    ).all()
    
    period_income = sum(inv.total for inv in period_invoices)
    period_profit = sum(inv.profit for inv in period_invoices)
    
    most_sold = db.session.query(
        Book.name,
        func.sum(InvoiceItem.quantity).label('total_sold')
    ).join(InvoiceItem).join(Invoice).filter(
        Invoice.created_at >= start,
        Invoice.created_at < end
    ).group_by(Book.id).order_by(func.sum(InvoiceItem.quantity).desc()).limit(5).all()
    
    low_stock_books = Book.query.filter(Book.quantity <= Book.low_stock_threshold).all()
    
    total_invoices = Invoice.query.count()
    total_books = Book.query.count()
    
    return render_template('dashboard/index.html',
        today_income=today_income,
        today_books_sold=today_books_sold,
        today_invoices_count=len(today_invoices),
        period_income=period_income,
        period_profit=period_profit,
        period_invoices_count=len(period_invoices),
        most_sold=most_sold,
        low_stock_books=low_stock_books,
        total_invoices=total_invoices,
        total_books=total_books,
        start_date=start_date,
        end_date=end_date
    )
