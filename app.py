import os
from flask import Flask
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)
    
    app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///maktaba.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_recycle': 300,
        'pool_pre_ping': True,
    }
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'الرجاء تسجيل الدخول للوصول إلى هذه الصفحة'
    login_manager.login_message_category = 'warning'
    
    with app.app_context():
        from models import User, Book, Invoice, InvoiceItem, AuditLog
        db.create_all()
        
        from routes.auth import auth_bp
        from routes.dashboard import dashboard_bp
        from routes.books import books_bp
        from routes.cashier import cashier_bp
        from routes.invoices import invoices_bp
        from routes.users import users_bp
        from routes.reports import reports_bp
        from routes.warehouse import warehouse_bp
        
        app.register_blueprint(auth_bp)
        app.register_blueprint(dashboard_bp)
        app.register_blueprint(books_bp)
        app.register_blueprint(cashier_bp)
        app.register_blueprint(invoices_bp)
        app.register_blueprint(users_bp)
        app.register_blueprint(reports_bp)
        app.register_blueprint(warehouse_bp)
        
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
