from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import Book, AuditLog
from extensions import db
from functools import wraps

books_bp = Blueprint('books', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.can_manage_books():
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@books_bp.route('/books')
@login_required
def index():
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = Book.query
    
    if search:
        query = query.filter(
            (Book.name.ilike(f'%{search}%')) | 
            (Book.barcode.ilike(f'%{search}%'))
        )
    
    if category:
        query = query.filter(Book.category == category)
    
    books = query.order_by(Book.name).all()
    categories = db.session.query(Book.category).distinct().all()
    categories = [c[0] for c in categories]
    
    return render_template('books/index.html', 
        books=books, 
        categories=categories,
        search=search,
        selected_category=category
    )

@books_bp.route('/books/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        barcode = request.form.get('barcode', '').strip()
        buying_price = float(request.form.get('buying_price', 0))
        selling_price = float(request.form.get('selling_price', 0))
        quantity = int(request.form.get('quantity', 0))
        is_external = request.form.get('is_external') == 'on'
        low_stock_threshold = int(request.form.get('low_stock_threshold', 5))
        
        if not name or not barcode:
            flash('اسم الكتاب والباركود مطلوبان', 'danger')
            return render_template('books/form.html', book=None)
        
        existing = Book.query.filter_by(barcode=barcode).first()
        if existing:
            flash('الباركود موجود مسبقاً', 'danger')
            return render_template('books/form.html', book=None)
        
        book = Book(
            name=name,
            category=category,
            barcode=barcode,
            buying_price=buying_price,
            selling_price=selling_price,
            quantity=quantity,
            is_external=is_external,
            low_stock_threshold=low_stock_threshold
        )
        
        db.session.add(book)
        db.session.commit()
        
        AuditLog.log(current_user.id, 'create', 'book', book.id, f'إضافة كتاب: {name}', request.remote_addr)
        
        flash('تم إضافة الكتاب بنجاح', 'success')
        return redirect(url_for('books.index'))
    
    categories = db.session.query(Book.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    return render_template('books/form.html', book=None, categories=categories)

@books_bp.route('/books/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    book = Book.query.get_or_404(id)
    
    if request.method == 'POST':
        book.name = request.form.get('name', '').strip()
        book.category = request.form.get('category', '').strip()
        new_barcode = request.form.get('barcode', '').strip()
        
        if new_barcode != book.barcode:
            existing = Book.query.filter_by(barcode=new_barcode).first()
            if existing:
                flash('الباركود موجود مسبقاً', 'danger')
                return render_template('books/form.html', book=book)
            book.barcode = new_barcode
        
        book.buying_price = float(request.form.get('buying_price', 0))
        book.selling_price = float(request.form.get('selling_price', 0))
        book.quantity = int(request.form.get('quantity', 0))
        book.is_external = request.form.get('is_external') == 'on'
        book.low_stock_threshold = int(request.form.get('low_stock_threshold', 5))
        
        db.session.commit()
        
        AuditLog.log(current_user.id, 'update', 'book', book.id, f'تعديل كتاب: {book.name}', request.remote_addr)
        
        flash('تم تحديث الكتاب بنجاح', 'success')
        return redirect(url_for('books.index'))
    
    categories = db.session.query(Book.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    return render_template('books/form.html', book=book, categories=categories)

@books_bp.route('/books/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete(id):
    book = Book.query.get_or_404(id)
    name = book.name
    
    db.session.delete(book)
    db.session.commit()
    
    AuditLog.log(current_user.id, 'delete', 'book', id, f'حذف كتاب: {name}', request.remote_addr)
    
    flash('تم حذف الكتاب بنجاح', 'success')
    return redirect(url_for('books.index'))

@books_bp.route('/api/books/search')
@login_required
def search_api():
    barcode = request.args.get('barcode', '')
    query = request.args.get('q', '')
    
    if barcode:
        book = Book.query.filter_by(barcode=barcode).first()
        if book:
            return jsonify({
                'found': True,
                'book': {
                    'id': book.id,
                    'name': book.name,
                    'barcode': book.barcode,
                    'selling_price': book.selling_price,
                    'quantity': book.quantity,
                    'is_external': book.is_external
                }
            })
        return jsonify({'found': False})
    
    if query:
        books = Book.query.filter(
            (Book.name.ilike(f'%{query}%')) | 
            (Book.barcode.ilike(f'%{query}%'))
        ).limit(10).all()
        
        return jsonify({
            'books': [{
                'id': b.id,
                'name': b.name,
                'barcode': b.barcode,
                'selling_price': b.selling_price,
                'quantity': b.quantity
            } for b in books]
        })
    
    return jsonify({'books': []})
