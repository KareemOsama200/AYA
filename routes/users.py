from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import User, AuditLog
from extensions import db
from functools import wraps

users_bp = Blueprint('users', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.can_manage_users():
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@users_bp.route('/users')
@login_required
@admin_required
def index():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('users/index.html', users=users)

@users_bp.route('/users/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        full_name = request.form.get('full_name', '').strip()
        role = request.form.get('role', 'employee')
        
        if not username or not email or not password or not full_name:
            flash('جميع الحقول مطلوبة', 'danger')
            return render_template('users/form.html', user=None)
        
        if role == 'super_admin' and not current_user.is_super_admin():
            flash('لا يمكنك إنشاء حساب مدير عام', 'danger')
            return render_template('users/form.html', user=None)
        
        existing_username = User.query.filter_by(username=username).first()
        if existing_username:
            flash('اسم المستخدم موجود مسبقاً', 'danger')
            return render_template('users/form.html', user=None)
        
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            flash('البريد الإلكتروني موجود مسبقاً', 'danger')
            return render_template('users/form.html', user=None)
        
        user = User(
            username=username,
            email=email,
            full_name=full_name,
            role=role
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        AuditLog.log(current_user.id, 'create', 'user', user.id, f'إنشاء مستخدم: {username}', request.remote_addr)
        
        flash('تم إضافة المستخدم بنجاح', 'success')
        return redirect(url_for('users.index'))
    
    return render_template('users/form.html', user=None)

@users_bp.route('/users/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    user = User.query.get_or_404(id)
    
    if user.is_super_admin() and not current_user.is_super_admin():
        flash('لا يمكنك تعديل حساب المدير العام', 'danger')
        return redirect(url_for('users.index'))
    
    if request.method == 'POST':
        user.username = request.form.get('username', '').strip()
        user.email = request.form.get('email', '').strip()
        user.full_name = request.form.get('full_name', '').strip()
        
        new_role = request.form.get('role', user.role)
        if new_role == 'super_admin' and not current_user.is_super_admin():
            flash('لا يمكنك ترقية مستخدم إلى مدير عام', 'danger')
            return render_template('users/form.html', user=user)
        
        if user.is_super_admin() and new_role != 'super_admin':
            super_admin_count = User.query.filter_by(role='super_admin').count()
            if super_admin_count <= 1:
                flash('يجب أن يكون هناك مدير عام واحد على الأقل', 'danger')
                return render_template('users/form.html', user=user)
        
        user.role = new_role
        
        password = request.form.get('password', '')
        if password:
            user.set_password(password)
        
        user.is_active = request.form.get('is_active') == 'on'
        
        db.session.commit()
        
        AuditLog.log(current_user.id, 'update', 'user', user.id, f'تعديل مستخدم: {user.username}', request.remote_addr)
        
        flash('تم تحديث المستخدم بنجاح', 'success')
        return redirect(url_for('users.index'))
    
    return render_template('users/form.html', user=user)

@users_bp.route('/users/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete(id):
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('لا يمكنك حذف حسابك الخاص', 'danger')
        return redirect(url_for('users.index'))
    
    if user.is_super_admin():
        super_admin_count = User.query.filter_by(role='super_admin').count()
        if super_admin_count <= 1:
            flash('لا يمكن حذف المدير العام الوحيد', 'danger')
            return redirect(url_for('users.index'))
    
    username = user.username
    db.session.delete(user)
    db.session.commit()
    
    AuditLog.log(current_user.id, 'delete', 'user', id, f'حذف مستخدم: {username}', request.remote_addr)
    
    flash('تم حذف المستخدم بنجاح', 'success')
    return redirect(url_for('users.index'))

@users_bp.route('/audit-log')
@login_required
@admin_required
def audit_log():
    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(100).all()
    return render_template('users/audit_log.html', logs=logs)
