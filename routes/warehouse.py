from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import Book
from extensions import db

warehouse_bp = Blueprint('warehouse', __name__)

@warehouse_bp.route('/warehouse')
@login_required
def index():
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    stock_filter = request.args.get('stock_filter', '')
    
    query = Book.query
    
    if search:
        query = query.filter(
            (Book.name.ilike(f'%{search}%')) | 
            (Book.barcode.ilike(f'%{search}%'))
        )
    
    if category:
        query = query.filter(Book.category == category)
    
    if stock_filter == 'low':
        query = query.filter(Book.quantity <= Book.low_stock_threshold)
    elif stock_filter == 'out':
        query = query.filter(Book.quantity == 0)
    
    books = query.order_by(Book.quantity.asc()).all()
    
    categories = db.session.query(Book.category).distinct().all()
    categories = [c[0] for c in categories]
    
    low_stock_count = Book.query.filter(Book.quantity <= Book.low_stock_threshold).count()
    out_of_stock_count = Book.query.filter(Book.quantity == 0).count()
    total_books = Book.query.count()
    total_quantity = db.session.query(db.func.sum(Book.quantity)).scalar() or 0
    
    return render_template('warehouse/index.html',
        books=books,
        categories=categories,
        search=search,
        selected_category=category,
        stock_filter=stock_filter,
        low_stock_count=low_stock_count,
        out_of_stock_count=out_of_stock_count,
        total_books=total_books,
        total_quantity=total_quantity
    )

@warehouse_bp.route('/api/warehouse/update-stock', methods=['POST'])
@login_required
def update_stock():
    if not current_user.can_manage_books():
        return jsonify({'success': False, 'message': 'غير مصرح'}), 403
    
    data = request.get_json()
    book_id = data.get('book_id')
    new_quantity = data.get('quantity')
    
    if book_id is None or new_quantity is None:
        return jsonify({'success': False, 'message': 'بيانات غير صحيحة'}), 400
    
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'success': False, 'message': 'الكتاب غير موجود'}), 404
    
    book.quantity = int(new_quantity)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'تم تحديث الكمية بنجاح',
        'is_low_stock': book.is_low_stock()
    })
