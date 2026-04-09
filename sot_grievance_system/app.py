from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sot-grievance-secret-key-123'
basedir = os.path.abspath(os.path.dirname(__file__))
instance_path = os.path.join(basedir, 'instance')
os.makedirs(instance_path, exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(instance_path, 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ----------------- #
# Database Models   #
# ----------------- #
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    grievances = db.relationship('Grievance', backref='student', lazy=True)

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Grievance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='Pending') # Pending, In Progress, Resolved
    remarks = db.Column(db.Text, nullable=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)

# Ensure database is automatically created with correct schema
with app.app_context():
    db.create_all()
    # Seed initial admin if missing
    if not Admin.query.filter_by(username='admin').first():
        admin_pw = generate_password_hash('admin123')
        admin = Admin(username='admin', password_hash=admin_pw)
        db.session.add(admin)
        db.session.commit()
        print("Created default admin (admin/admin123)")

# Context processor to inject user session info into all templates
@app.context_processor
def inject_user():
    return dict(session=session)

# ----------------- #
# Helper Decorators #
# ----------------- #
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'student_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Admin access required.', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ----------------- #
# View Routes       #
# ----------------- #
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password_input = request.form.get('password')
        department = request.form.get('department')
        
        # Validation
        if Student.query.filter_by(email=email).first():
            flash('Email address already registered.', 'danger')
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password_input)
        new_student = Student(name=name, email=email, password=hashed_pw, department=department)
        db.session.add(new_student)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password_input = request.form.get('password')
        
        student = Student.query.filter_by(email=email).first()
        if student and check_password_hash(student.password, password_input):
            session['student_id'] = student.id
            session['student_name'] = student.name
            flash('Logged in successfully.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            
    return render_template('login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password_input = request.form.get('password')
        
        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password_input):
            session['admin_id'] = admin.id
            session['admin_username'] = admin.username
            flash('Admin logged in successfully.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')
            
    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    student = Student.query.get(session['student_id'])
    grievances = Grievance.query.filter_by(student_id=student.id).order_by(Grievance.date.desc()).all()
    return render_template('dashboard.html', grievances=grievances, user=student)

@app.route('/submit_grievance', methods=['GET', 'POST'])
@login_required
def submit_grievance():
    if request.method == 'POST':
        subject = request.form.get('subject')
        description = request.form.get('description')
        
        new_grievance = Grievance(
            student_id=session['student_id'],
            subject=subject,
            description=description
        )
        db.session.add(new_grievance)
        db.session.commit()
        
        flash('Your grievance has been submitted successfully.', 'success')
        return redirect(url_for('dashboard'))
    return render_template('submit_grievance.html')

@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    # Show all grievances appropriately sorted
    status_filter = request.args.get('status')
    if status_filter and status_filter in ['Pending', 'In Progress', 'Resolved']:
        grievances = Grievance.query.filter_by(status=status_filter).order_by(Grievance.date.desc()).all()
    else:
        grievances = Grievance.query.order_by(Grievance.date.desc()).all()
        
    return render_template('admin_dashboard.html', grievances=grievances)

@app.route('/update_status/<int:id>', methods=['POST'])
@admin_required
def update_status(id):
    grievance = Grievance.query.get_or_404(id)
    status = request.form.get('status')
    remarks = request.form.get('remarks')
    
    if status in ['Pending', 'In Progress', 'Resolved']:
        grievance.status = status
    if remarks:
        grievance.remarks = remarks
        
    db.session.commit()
    flash(f'Grievance #{id} status updated.', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
