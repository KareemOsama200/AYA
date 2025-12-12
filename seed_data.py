def seed_database():
    from app import app
    from extensions import db
    from models import User, Book
    
    with app.app_context():
        if User.query.first():
            print('Database already has data. Skipping seed.')
            return
        
        super_admin = User(
            username='admin',
            email='admin@maktaba.com',
            full_name='مدير النظام',
            role='super_admin'
        )
        super_admin.set_password('admin123')
        db.session.add(super_admin)
        
        employee = User(
            username='employee',
            email='employee@maktaba.com',
            full_name='موظف المبيعات',
            role='employee'
        )
        employee.set_password('employee123')
        db.session.add(employee)
        
        books = [
            Book(name='القرآن الكريم', category='كتب دينية', barcode='1000000001', buying_price=50, selling_price=75, quantity=100, is_external=False),
            Book(name='رياض الصالحين', category='كتب دينية', barcode='1000000002', buying_price=30, selling_price=45, quantity=50, is_external=False),
            Book(name='صحيح البخاري', category='كتب دينية', barcode='1000000003', buying_price=80, selling_price=120, quantity=25, is_external=False),
            Book(name='الرياضيات للصف الأول', category='كتب خارجية', barcode='2000000001', buying_price=20, selling_price=35, quantity=200, is_external=True),
            Book(name='اللغة العربية للصف الثاني', category='كتب خارجية', barcode='2000000002', buying_price=22, selling_price=38, quantity=180, is_external=True),
            Book(name='العلوم للصف الثالث', category='كتب خارجية', barcode='2000000003', buying_price=25, selling_price=40, quantity=150, is_external=True),
            Book(name='الدراسات الاجتماعية للصف الرابع', category='كتب خارجية', barcode='2000000004', buying_price=23, selling_price=37, quantity=3, is_external=True),
            Book(name='قصة الأيام - طه حسين', category='أدب عربي', barcode='3000000001', buying_price=35, selling_price=55, quantity=40, is_external=False),
            Book(name='البؤساء - فيكتور هوغو', category='روايات عالمية', barcode='3000000002', buying_price=45, selling_price=70, quantity=30, is_external=False),
            Book(name='ألف ليلة وليلة', category='أدب عربي', barcode='3000000003', buying_price=60, selling_price=90, quantity=2, is_external=False),
            Book(name='كراسة خط عربي', category='مستلزمات', barcode='4000000001', buying_price=5, selling_price=10, quantity=500, is_external=False),
            Book(name='دفتر 100 ورقة', category='مستلزمات', barcode='4000000002', buying_price=8, selling_price=15, quantity=300, is_external=False),
        ]
        
        for book in books:
            db.session.add(book)
        
        db.session.commit()
        print('Database seeded successfully!')
        print('Super Admin: admin / admin123')
        print('Employee: employee / employee123')

if __name__ == '__main__':
    seed_database()
