from flask import Flask, render_template, redirect, url_for, flash, request, abort, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
import datetime
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_12345'
# Updated to use direct MySQL connection if configured, else fallback to SQLite for local development
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:password@localhost/online_exam_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# Models
class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('Admin', 'Faculty', 'Student'), nullable=False)
    results = db.relationship('Result', backref='student', lazy=True)

class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    exams = db.relationship('Exam', backref='subject', lazy=True)

class Exam(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'))
    faculty_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    duration = db.Column(db.Integer, nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)
    exam_date = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    questions = db.relationship('Question', backref='exam', lazy=True, cascade="all, delete-orphan")

class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', ondelete='CASCADE'))
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False)
    marks = db.Column(db.Integer, default=1)

class Result(db.Model):
    __tablename__ = 'results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', ondelete='CASCADE'))
    marks_obtained = db.Column(db.Integer)
    total_marks = db.Column(db.Integer)
    status = db.Column(db.String(20))
    completed_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login unsuccessful. Please check email and password.', 'danger')
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(name=name, email=email, password=hashed_password, role=role)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'Admin':
        return render_template('admin/dashboard.html', 
                               student_count=User.query.filter_by(role='Student').count(),
                               faculty_count=User.query.filter_by(role='Faculty').count(),
                               exam_count=Exam.query.count())
    elif current_user.role == 'Faculty':
        return render_template('faculty/dashboard.html',
                               my_exams=Exam.query.filter_by(faculty_id=current_user.id).all())
    else:
        results = Result.query.filter_by(student_id=current_user.id).all()
        available_exams = Exam.query.filter_by(is_active=True).all()
        # Filter exams already taken
        taken_exam_ids = [r.exam_id for r in results]
        available_exams = [e for e in available_exams if e.id not in taken_exam_ids]
        return render_template('student/dashboard.html', results=results, exams=available_exams)

# Student Routes
@app.route('/exam/<int:exam_id>')
@login_required
def take_exam(exam_id):
    if current_user.role != 'Student':
        abort(403)
    exam = Exam.query.get_or_404(exam_id)
    # Check if already taken
    existing_result = Result.query.filter_by(student_id=current_user.id, exam_id=exam_id).first()
    if existing_result:
        flash('You have already attempted this exam.', 'warning')
        return redirect(url_for('dashboard'))
    
    questions = Question.query.filter_by(exam_id=exam_id).all()
    random.shuffle(questions)
    return render_template('student/exam.html', exam=exam, questions=questions)

@app.route('/submit-exam/<int:exam_id>', methods=['POST'])
@login_required
def submit_exam(exam_id):
    if current_user.role != 'Student':
        abort(403)
    exam = Exam.query.get_or_404(exam_id)
    questions = Question.query.filter_by(exam_id=exam_id).all()
    
    score = 0
    total_marks = 0
    
    for q in questions:
        total_marks += q.marks
        user_answer = request.form.get(f'question_{q.id}')
        if user_answer == q.correct_option:
            score += q.marks
            
    status = 'Pass' if (score / total_marks) >= 0.4 else 'Fail'
    
    result = Result(student_id=current_user.id, exam_id=exam.id, 
                    marks_obtained=score, total_marks=total_marks, status=status)
    db.session.add(result)
    db.session.commit()
    
    flash(f'Exam submitted! You scored {score}/{total_marks}', 'success')
    return redirect(url_for('dashboard'))

# Placeholder routes for sidebar links
@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'Admin': abort(403)
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/subjects')
@login_required
def admin_subjects():
    if current_user.role != 'Admin': abort(403)
    subjects = Subject.query.all()
    return render_template('admin/subjects.html', subjects=subjects)

@app.route('/faculty/exams')
@login_required
def faculty_exams():
    if current_user.role != 'Faculty': abort(403)
    exams = Exam.query.filter_by(faculty_id=current_user.id).all()
    return render_template('faculty/exams.html', exams=exams)

@app.route('/faculty/questions')
@login_required
def faculty_questions():
    if current_user.role != 'Faculty': abort(403)
    return render_template('faculty/questions.html')

@app.route('/student/exams')
@login_required
def student_exams():
    if current_user.role != 'Student': abort(403)
    return redirect(url_for('dashboard'))

@app.route('/student/history')
@login_required
def student_history():
    if current_user.role != 'Student': abort(403)
    results = Result.query.filter_by(student_id=current_user.id).all()
    return render_template('student/results.html', results=results)

if __name__ == '__main__':
    with app.app_context():
        # This will create tables if they don't exist
        # Requires mysql to be running and credentials in app.config
        try:
            db.create_all()
        except Exception as e:
            print(f"Database error: {e}. Falling back or please check config.")
    app.run(debug=True)
