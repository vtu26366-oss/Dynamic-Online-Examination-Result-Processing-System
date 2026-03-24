# Online Examination System (ExamPro)

A modern, responsive, and robust online examination system built with Python (Flask) and MySQL.

## Features
- **Role-Based Access**: Specialized dashboards for Admin, Faculty, and Students.
- **Admin Dashboard**: Manage students, faculty, and subjects.
- **Faculty Dashboard**: Create exams, manage question banks, and view performance.
- **Student Dashboard**: Attempt timed exams and view results history.
- **Secure Exam Hub**: 
  - Time-limited sessions with auto-submission.
  - Question randomization.
  - Automatic grading for MCQs.
- **Premium Design**: Glassmorphism UI using Bootstrap 5 and custom CSS.

## Technology Stack
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Backend**: Python 3 (Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt)
- **Database**: MySQL

## Prerequisites
- Python 3.x installed
- MySQL Server installed and running

## Setup Instructions

1. **Clone/Extract the project**:
   - Navigate to the project directory: `cd "shashi fullstack"`

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Database Setup**:
   - Open your MySQL terminal or GUI (like Workbench).
   - Run the commands in `database.sql` to create the schema and initial data.
   - **Important**: Update the `SQLALCHEMY_DATABASE_URI` in `app.py` with your MySQL username and password:
     ```python
     app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://USERNAME:PASSWORD@localhost/online_exam_db'
     ```

4. **Run the Application**:
   ```bash
   python app.py
   ```
   The app will be available at `http://127.0.0.1:5000`

## Initial Login Credentials
| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@exam.com` | `admin123` |
| Faculty | `faculty@exam.com` | `admin123` |
| Student | `student@exam.com` | `admin123` |

## Folder Structure
- `app.py`: Main application logic and routes.
- `static/`: CSS and JavaScript assets.
- `templates/`: Jinja2 HTML templates divided by user roles.
- `database.sql`: SQL script for database initialization.
