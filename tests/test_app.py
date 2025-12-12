import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from extensions import db
from models import User, Book, Invoice, InvoiceItem

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.app_context():
        db.create_all()
        
        admin = User(
            username='testadmin',
            email='admin@test.com',
            full_name='Test Admin',
            role='super_admin'
        )
        admin.set_password('password123')
        db.session.add(admin)
        
        employee = User(
            username='testemployee',
            email='employee@test.com',
            full_name='Test Employee',
            role='employee'
        )
        employee.set_password('password123')
        db.session.add(employee)
        
        book = Book(
            name='كتاب اختبار',
            category='اختبار',
            barcode='TEST001',
            buying_price=10.0,
            selling_price=20.0,
            quantity=100
        )
        db.session.add(book)
        
        db.session.commit()
        
        yield app
        
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_client(client):
    client.post('/login', data={
        'username': 'testadmin',
        'password': 'password123'
    })
    return client

class TestAuthentication:
    def test_login_page_loads(self, client):
        response = client.get('/login')
        assert response.status_code == 200
        assert 'تسجيل الدخول'.encode() in response.data
    
    def test_login_success(self, client):
        response = client.post('/login', data={
            'username': 'testadmin',
            'password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200
    
    def test_login_failure(self, client):
        response = client.post('/login', data={
            'username': 'testadmin',
            'password': 'wrongpassword'
        })
        assert 'غير صحيحة'.encode() in response.data
    
    def test_logout(self, auth_client):
        response = auth_client.get('/logout', follow_redirects=True)
        assert response.status_code == 200

class TestBooks:
    def test_books_list(self, auth_client):
        response = auth_client.get('/books')
        assert response.status_code == 200
        assert 'كتاب اختبار'.encode() in response.data
    
    def test_add_book(self, auth_client, app):
        response = auth_client.post('/books/add', data={
            'name': 'كتاب جديد',
            'category': 'تصنيف جديد',
            'barcode': 'NEW001',
            'buying_price': '15',
            'selling_price': '25',
            'quantity': '50',
            'low_stock_threshold': '5'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        
        with app.app_context():
            book = Book.query.filter_by(barcode='NEW001').first()
            assert book is not None
            assert book.name == 'كتاب جديد'
    
    def test_book_search_api(self, auth_client):
        response = auth_client.get('/api/books/search?barcode=TEST001')
        assert response.status_code == 200
        data = response.get_json()
        assert data['found'] == True
        assert data['book']['name'] == 'كتاب اختبار'

class TestCashier:
    def test_cashier_page(self, auth_client):
        response = auth_client.get('/cashier')
        assert response.status_code == 200
        assert 'الكاشير'.encode() in response.data
    
    def test_checkout(self, auth_client, app):
        with app.app_context():
            book = Book.query.filter_by(barcode='TEST001').first()
            book_id = book.id
            initial_quantity = book.quantity
        
        response = auth_client.post('/api/cashier/checkout', 
            json={
                'items': [{
                    'book_id': book_id,
                    'quantity': 2,
                    'discount_type': 'percent',
                    'discount_value': 10
                }],
                'customer_name': 'عميل اختبار',
                'global_discount_type': 'percent',
                'global_discount_value': 0,
                'tax_rate': 0
            },
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == True
        assert 'invoice_number' in data
        
        with app.app_context():
            book = Book.query.filter_by(barcode='TEST001').first()
            assert book.quantity == initial_quantity - 2
    
    def test_checkout_with_discount(self, auth_client, app):
        with app.app_context():
            book = Book.query.filter_by(barcode='TEST001').first()
            book_id = book.id
        
        response = auth_client.post('/api/cashier/checkout',
            json={
                'items': [{
                    'book_id': book_id,
                    'quantity': 1,
                    'discount_type': 'fixed',
                    'discount_value': 5
                }],
                'global_discount_type': 'percent',
                'global_discount_value': 10,
                'tax_rate': 0
            },
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == True
        assert data['total'] == 13.5

class TestDashboard:
    def test_dashboard_loads(self, auth_client):
        response = auth_client.get('/dashboard')
        assert response.status_code == 200
        assert 'لوحة التحكم'.encode() in response.data

class TestWarehouse:
    def test_warehouse_loads(self, auth_client):
        response = auth_client.get('/warehouse')
        assert response.status_code == 200
        assert 'المخزون'.encode() in response.data

class TestInvoices:
    def test_invoices_list(self, auth_client):
        response = auth_client.get('/invoices')
        assert response.status_code == 200

class TestReports:
    def test_reports_page(self, auth_client):
        response = auth_client.get('/reports')
        assert response.status_code == 200
        assert 'التقارير'.encode() in response.data

class TestUsers:
    def test_users_list(self, auth_client):
        response = auth_client.get('/users')
        assert response.status_code == 200
    
    def test_add_user(self, auth_client, app):
        response = auth_client.post('/users/add', data={
            'username': 'newuser',
            'email': 'new@test.com',
            'password': 'newpass123',
            'full_name': 'مستخدم جديد',
            'role': 'employee'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        
        with app.app_context():
            user = User.query.filter_by(username='newuser').first()
            assert user is not None
