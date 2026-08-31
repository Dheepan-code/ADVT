from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user import User
from functools import wraps

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in as an administrator.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        if session.get('role') != 'admin':
            flash('Access denied. Administrator privileges required.', 'danger')
            return redirect(url_for('personal.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin.group_dashboard'))
        return redirect(url_for('personal.dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        student_id = request.form.get('student_id', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        department = request.form.get('department', '').strip()
        academic_year = request.form.get('academic_year', '').strip()

        # Validation
        if not name or not email or not password:
            flash('Please fill in all required fields.', 'danger')
            return render_template('register.html', name=name, student_id=student_id, email=email, department=department, academic_year=academic_year)

        if password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
            return render_template('register.html', name=name, student_id=student_id, email=email, department=department, academic_year=academic_year)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html', name=name, student_id=student_id, email=email, department=department, academic_year=academic_year)

        # Check existing email
        existing_user = User.get_by_email(email)
        if existing_user:
            flash('An account with this email address already exists. Please log in.', 'warning')
            return redirect(url_for('auth.login'))

        try:
            user_id = User.create(
                name=name,
                student_id=student_id,
                email=email,
                password=password,
                role='student',
                department=department,
                academic_year=academic_year
            )
            
            # Automatically set session after registration
            session['user_id'] = user_id
            session['name'] = name
            session['email'] = email
            session['role'] = 'student'
            session['department'] = department
            session['academic_year'] = academic_year
            
            flash('Registration successful! Welcome to the Wellness Dashboard.', 'success')
            return redirect(url_for('personal.survey'))
        except Exception as e:
            flash(f'An error occurred during registration: {str(e)}', 'danger')
            return render_template('register.html')

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin.group_dashboard'))
        return redirect(url_for('personal.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please provide both email and password.', 'danger')
            return render_template('login.html', email=email)

        user = User.get_by_email(email)
        if not user or not User.verify_password(user['password_hash'], password):
            flash('Invalid email or password. Please try again.', 'danger')
            return render_template('login.html', email=email)

        # Set session
        session['user_id'] = user['id']
        session['name'] = user['name']
        session['email'] = user['email']
        session['role'] = user['role']
        session['department'] = user.get('department', '')
        session['academic_year'] = user.get('academic_year', '')

        flash(f'Welcome back, {user["name"]}!', 'success')
        
        next_page = request.args.get('next')
        if next_page and next_page.startswith('/'):
            return redirect(next_page)
            
        if user['role'] == 'admin':
            return redirect(url_for('admin.group_dashboard'))
        return redirect(url_for('personal.dashboard'))

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been successfully logged out.', 'info')
    return redirect(url_for('index'))
