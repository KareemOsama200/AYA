# مكتبة اية - Maktabat Aya Library Management System

نظام إدارة مكتبة متكامل باللغة العربية مع دعم الباركود والفواتير والتقارير.

A complete Arabic library/bookstore management system with barcode support, invoicing, and reporting.

---

## المميزات / Features

### باللغة العربية:
- إدارة الكتب والمنتجات (إضافة، تعديل، حذف)
- نظام كاشير سريع مع دعم الباركود
- الفواتير مع الخصومات (على مستوى العنصر والفاتورة)
- تصدير الفواتير كـ PDF
- لوحة تحكم مع إحصائيات المبيعات
- إدارة المخزون مع تنبيهات النقص
- نظام صلاحيات (مدير عام، مدير، موظف)
- تقارير المبيعات مع التصدير لـ Excel و PDF
- سجل العمليات (Audit Log)
- واجهة عربية RTL متجاوبة

### In English:
- Book/Product management (CRUD)
- Fast cashier/POS with barcode scanner support
- Invoicing with item-level and global discounts
- PDF invoice export with Arabic support
- Admin dashboard with sales metrics
- Inventory management with low-stock alerts
- Role-based access (Super Admin, Admin, Employee)
- Sales reports with Excel and PDF export
- Audit logging for all actions
- Responsive Arabic RTL interface

---

## متطلبات التشغيل / Requirements

- Python 3.11+
- Flask and dependencies (see requirements.txt)

---

## التثبيت المحلي / Local Installation

```bash
# Clone the repository
git clone <repository-url>
cd maktabat-aya

# Create virtual environment (optional)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Open http://localhost:5000 in your browser.

---

## بيانات الدخول الافتراضية / Default Login Credentials

### المدير العام / Super Admin:
- **Username:** `admin`
- **Password:** `admin123`

### الموظف / Employee:
- **Username:** `employee`
- **Password:** `employee123`

---

## النشر على PythonAnywhere / PythonAnywhere Deployment

### 1. إنشاء حساب / Create Account
- قم بإنشاء حساب على [PythonAnywhere](https://www.pythonanywhere.com)
- الحساب المجاني يكفي للتجربة، لكن الحساب المدفوع ($5/شهر) يوفر موارد أكثر

### 2. رفع الملفات / Upload Files
```bash
# في PythonAnywhere Bash console:
git clone <your-repository-url> maktabat-aya
cd maktabat-aya
```

### 3. إنشاء البيئة الافتراضية / Create Virtual Environment
```bash
mkvirtualenv --python=/usr/bin/python3.11 maktaba-env
pip install -r requirements.txt
```

### 4. إعداد تطبيق الويب / Configure Web App
1. اذهب إلى Web tab
2. اختر "Add a new web app"
3. اختر "Manual configuration" ثم Python 3.11
4. عدّل WSGI configuration file:

```python
import sys
import os

project_home = '/home/YOUR_USERNAME/maktabat-aya'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ['SESSION_SECRET'] = 'your-secret-key-here-change-this'

from app import app as application
```

### 5. إعداد الملفات الثابتة / Configure Static Files
في Web tab، أضف:
- URL: `/static/`
- Directory: `/home/YOUR_USERNAME/maktabat-aya/static`

### 6. تهيئة قاعدة البيانات / Initialize Database
```bash
cd ~/maktabat-aya
python seed_data.py
```

### 7. إعادة تحميل التطبيق / Reload App
اضغط على زر "Reload" في Web tab

---

## هيكل المشروع / Project Structure

```
maktabat-aya/
├── app.py              # Flask application factory
├── models.py           # Database models
├── seed_data.py        # Sample data seeder
├── routes/
│   ├── auth.py         # Authentication routes
│   ├── dashboard.py    # Dashboard routes
│   ├── books.py        # Book management routes
│   ├── cashier.py      # POS/Cashier routes
│   ├── invoices.py     # Invoice routes
│   ├── users.py        # User management routes
│   ├── reports.py      # Reports routes
│   └── warehouse.py    # Inventory routes
├── templates/          # Jinja2 HTML templates
├── static/
│   ├── css/style.css   # Custom styles
│   └── js/main.js      # JavaScript
├── utils/
│   ├── pdf_generator.py    # PDF generation
│   └── excel_generator.py  # Excel export
├── tests/
│   └── test_app.py     # Unit tests
└── requirements.txt    # Python dependencies
```

---

## تشغيل الاختبارات / Running Tests

```bash
pytest tests/ -v
```

---

## المكتبات المستخدمة / Third-Party Libraries

| Library | License | Purpose |
|---------|---------|---------|
| Flask | BSD-3-Clause | Web framework |
| Flask-SQLAlchemy | BSD-3-Clause | ORM |
| Flask-Login | MIT | Authentication |
| Flask-WTF | BSD-3-Clause | Forms & CSRF |
| ReportLab | BSD | PDF generation |
| python-bidi | LGPL | RTL text support |
| arabic-reshaper | MIT | Arabic text rendering |
| openpyxl | MIT | Excel export |
| Werkzeug | BSD-3-Clause | Password hashing |
| Bootstrap 5 | MIT | Frontend CSS framework |

---

## الترخيص / License

MIT License

---

## المطور / Developer

Built for مكتبة اية (Maktabat Aya)
