from flask import Blueprint, render_template, request, redirect, url_for, flash, make_response
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from models import Invoice, InvoiceItem, Book
from extensions import db
from utils.pdf_generator import generate_invoice_pdf

invoices_bp = Blueprint('invoices', __name__)

@invoices_bp.route('/invoices')
@login_required
def index():
    search = request.args.get('search', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    query = Invoice.query
    
    if search:
        query = query.filter(
            (Invoice.invoice_number.ilike(f'%{search}%')) |
            (Invoice.customer_name.ilike(f'%{search}%'))
        )
    
    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Invoice.created_at >= start)
        except:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(Invoice.created_at < end)
        except:
            pass
    
    invoices = query.order_by(Invoice.created_at.desc()).all()
    
    return render_template('invoices/index.html', 
        invoices=invoices,
        search=search,
        start_date=start_date,
        end_date=end_date
    )

@invoices_bp.route('/invoices/<int:id>')
@login_required
def view(id):
    invoice = Invoice.query.get_or_404(id)
    return render_template('invoices/view.html', invoice=invoice)

@invoices_bp.route('/invoices/<int:id>/pdf')
@login_required
def pdf(id):
    invoice = Invoice.query.get_or_404(id)
    
    pdf_content = generate_invoice_pdf(invoice)
    
    response = make_response(pdf_content)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=invoice_{invoice.invoice_number}.pdf'
    
    return response

@invoices_bp.route('/invoices/<int:id>/print')
@login_required
def print_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    return render_template('invoices/print.html', invoice=invoice)
