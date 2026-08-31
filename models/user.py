from database.db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash

class User:
    @staticmethod
    def create(name, student_id, email, password, role='student', department=None, academic_year=None):
        """Creates a new user record with a hashed password."""
        password_hash = generate_password_hash(password)
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (name, student_id, email, password_hash, role, department, academic_year)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, student_id, email, password_hash, role, department, academic_year))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    @staticmethod
    def get_by_email(email):
        """Retrieves user by email address."""
        conn = get_db_connection()
        try:
            user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
            return dict(user) if user else None
        finally:
            conn.close()

    @staticmethod
    def get_by_id(user_id):
        """Retrieves user by primary key ID."""
        conn = get_db_connection()
        try:
            user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
            return dict(user) if user else None
        finally:
            conn.close()

    @staticmethod
    def verify_password(stored_password_hash, password):
        """Verifies candidate password against stored hash."""
        return check_password_hash(stored_password_hash, password)
