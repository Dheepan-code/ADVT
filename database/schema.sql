-- Student Mental Wellness & Lifestyle Analytics Dashboard Schema
-- Compatible with SQLite and easily portable to MySQL

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    student_id VARCHAR(50),
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'student',
    department VARCHAR(100),
    academic_year VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wellness_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    age INTEGER,
    gender VARCHAR(50),
    sleep_hours REAL,
    study_hours REAL,
    screen_time REAL,
    exercise_days INTEGER,
    stress_level INTEGER,
    mood VARCHAR(50),
    academic_performance REAL,
    attendance REAL,
    survey_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_wellness_user_id ON wellness_records (user_id);
CREATE INDEX IF NOT EXISTS idx_wellness_created_at ON wellness_records (created_at);
