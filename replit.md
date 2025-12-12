# مكتبة اية - Maktabat Aya Library Management System

## Overview
A complete Arabic library/bookstore management system with:
- Point-of-sale (POS) with barcode scanner support
- Inventory management with low-stock alerts
- Invoice generation with PDF export
- Admin dashboard with sales metrics
- Role-based access control (Super Admin, Admin, Employee)
- Sales reports with Excel and PDF export
- Arabic RTL interface

## Tech Stack
- **Backend:** Python 3.11, Flask, Flask-SQLAlchemy, Flask-Login
- **Database:** SQLite (development), MySQL compatible for production
- **Frontend:** Bootstrap 5 RTL, Cairo Arabic font
- **PDF Generation:** ReportLab with arabic-reshaper and python-bidi
- **Excel Export:** openpyxl

## Project Structure
```
├── app.py              # Flask application factory
├── models.py           # Database models (User, Book, Invoice, InvoiceItem, AuditLog)
├── seed_data.py        # Sample data seeder
├── routes/             # Blueprint routes
│   ├── auth.py         # Login/logout
│   ├── dashboard.py    # Admin dashboard
│   ├── books.py        # Book CRUD
│   ├── cashier.py      # POS interface
│   ├── invoices.py     # Invoice management
│   ├── users.py        # User management
│   ├── reports.py      # Sales reports
│   └── warehouse.py    # Inventory management
├── templates/          # Jinja2 templates (Arabic RTL)
├── static/             # CSS, JS, fonts
├── utils/              # PDF and Excel generators
└── tests/              # pytest unit tests
```

## Running the Application
The application runs on port 5000. Access at the provided URL.

## Default Credentials
- **Super Admin:** admin / admin123
- **Employee:** employee / employee123

## Key Features
1. **Cashier/POS:** Fast barcode scanning, item & global discounts, tax calculation
2. **Books:** Full CRUD, barcode, buying/selling prices, external book flag
3. **Warehouse:** Stock levels, low-stock alerts, quick quantity updates
4. **Invoices:** Auto-numbering, PDF export with Arabic support
5. **Reports:** Date range filtering, Excel/PDF export, profit calculation
6. **Users:** Role-based permissions, audit logging

## User Preferences
- Arabic RTL interface
- Egyptian currency (ج.م)
- Cairo font for Arabic text
