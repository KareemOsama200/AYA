from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Book, Invoice, InvoiceItem, AuditLog
from extensions import db

cashier_bp = Blueprint('cashier', __name__)

@cashier_bp.route('/cashier')
@login_required
def index():
    return render_template('cashier/index.html')

@cashier_bp.route('/api/cashier/checkout', methods=['POST'])
@login_required
def checkout():
    data = request.get_json()
    
    if not data or not data.get('items'):
        return jsonify({'success': False, 'message': 'لا توجد عناصر في الفاتورة'}), 400
    
    items = data.get('items', [])
    customer_name = data.get('customer_name', '')
    global_discount_type = data.get('global_discount_type', 'percent')
    global_discount_value = float(data.get('global_discount_value', 0))
    tax_rate = float(data.get('tax_rate', 0))
    
    invoice = Invoice(
        invoice_number=Invoice.generate_invoice_number(),
        customer_name=customer_name,
        user_id=current_user.id,
        global_discount_type=global_discount_type,
        global_discount_value=global_discount_value,
        tax_rate=tax_rate
    )
    
    db.session.add(invoice)
    
    for item_data in items:
        book_id = item_data.get('book_id')
        quantity = int(item_data.get('quantity', 1))
        discount_type = item_data.get('discount_type', 'percent')
        discount_value = float(item_data.get('discount_value', 0))
        
        book = Book.query.get(book_id)
        if not book:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'الكتاب غير موجود'}), 400
        
        if book.quantity < quantity:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'الكمية المتوفرة من "{book.name}" غير كافية'}), 400
        
        item = InvoiceItem(
            invoice=invoice,
            book_id=book_id,
            quantity=quantity,
            unit_price=book.selling_price,
            discount_type=discount_type,
            discount_value=discount_value
        )
        item.calculate_totals()
        db.session.add(item)
        
        book.quantity -= quantity
    
    invoice.calculate_totals()
    db.session.commit()
    
    AuditLog.log(
        current_user.id, 
        'create', 
        'invoice', 
        invoice.id, 
        f'إنشاء فاتورة رقم {invoice.invoice_number} بقيمة {invoice.total:.2f}', 
        request.remote_addr
    )
    
    return jsonify({
        'success': True,
        'invoice_id': invoice.id,
        'invoice_number': invoice.invoice_number,
        'total': invoice.total,
        'message': 'تم إنشاء الفاتورة بنجاح'
    })

@cashier_bp.route('/api/cashier/quick-sale', methods=['POST'])
@login_required
def quick_sale():
    data = request.get_json()
    barcode = data.get('barcode')
    
    if not barcode:
        return jsonify({'success': False, 'message': 'الباركود مطلوب'}), 400
    
    book = Book.query.filter_by(barcode=barcode).first()
    if not book:
        return jsonify({'success': False, 'message': 'الكتاب غير موجود'}), 404
    
    if book.quantity < 1:
        return jsonify({'success': False, 'message': 'الكتاب غير متوفر في المخزون'}), 400
    
    invoice = Invoice(
        invoice_number=Invoice.generate_invoice_number(),
        user_id=current_user.id
    )
    db.session.add(invoice)
    
    item = InvoiceItem(
        invoice=invoice,
        book_id=book.id,
        quantity=1,
        unit_price=book.selling_price,
        discount_type='percent',
        discount_value=0
    )
    item.calculate_totals()
    db.session.add(item)
    
    book.quantity -= 1
    
    invoice.calculate_totals()
    db.session.commit()
    
    AuditLog.log(
        current_user.id, 
        'create', 
        'invoice', 
        invoice.id, 
        f'بيع سريع: {book.name}', 
        request.remote_addr
    )
    
    return jsonify({
        'success': True,
        'invoice_id': invoice.id,
        'invoice_number': invoice.invoice_number,
        'book_name': book.name,
        'total': invoice.total
    })
