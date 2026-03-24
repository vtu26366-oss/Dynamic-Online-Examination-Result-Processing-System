-- Online Examination System Database Schema

CREATE DATABASE IF NOT EXISTS online_exam_db;
USE online_exam_db;

-- Users Table (Handles common login info)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('Admin', 'Faculty', 'Student') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Subjects Table
CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

-- Exams Table
CREATE TABLE IF NOT EXISTS exams (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    subject_id INT,
    faculty_id INT,
    duration INT NOT NULL, -- In minutes
    total_marks INT NOT NULL,
    exam_date DATETIME,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (faculty_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Questions Table
CREATE TABLE IF NOT EXISTS questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    exam_id INT,
    question_text TEXT NOT NULL,
    option_a VARCHAR(255) NOT NULL,
    option_b VARCHAR(255) NOT NULL,
    option_c VARCHAR(255) NOT NULL,
    option_d VARCHAR(255) NOT NULL,
    correct_option CHAR(1) NOT NULL, -- A, B, C, D
    marks INT DEFAULT 1,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
);

-- Student-Exam Results Table
CREATE TABLE IF NOT EXISTS results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    exam_id INT,
    marks_obtained INT,
    total_marks INT,
    status VARCHAR(20), -- Pass/Fail
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
);

-- Sample Data
INSERT INTO users (name, email, password, role) VALUES 
('Admin User', 'admin@exam.com', '$2b$12$R.S5eD9C.eO6Ue9A0.gYyOe3X2E1F.gYyOe3X2E1F.gYyOe3X2E1F', 'Admin'), -- pass: admin123 (hashed sample)
('Faculty User', 'faculty@exam.com', '$2b$12$R.S5eD9C.eO6Ue9A0.gYyOe3X2E1F.gYyOe3X2E1F.gYyOe3X2E1F', 'Faculty'), -- pass: admin123
('Student User', 'student@exam.com', '$2b$12$R.S5eD9C.eO6Ue9A0.gYyOe3X2E1F.gYyOe3X2E1F.gYyOe3X2E1F', 'Student'); -- pass: admin123

INSERT INTO subjects (name, description) VALUES 
('Computer Science', 'Fundamentals of CS, Algorithms and Data Structures'),
('Mathematics', 'Calculus, Algebra and Statistics');
