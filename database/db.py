import sqlite3
import os
from pathlib import Path
from werkzeug.security import generate_password_hash
from config import Config

def get_db_connection():
    """Establishes connection to the SQLite database with Row factory."""
    db_path = Config.DATABASE_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Initializes the database schema and seeds the default admin user."""
    schema_path = os.path.join(Path(__file__).resolve().parent, 'schema.sql')
    with open(schema_path, 'r') as f:
        schema_sql = f.read()

    conn = get_db_connection()
    try:
        conn.executescript(schema_sql)
        
        # Seed default Admin account if not exists
        admin_email = 'admin@university.edu'
        admin_user = conn.execute('SELECT id FROM users WHERE email = ?', (admin_email,)).fetchone()
        if not admin_user:
            password_hash = generate_password_hash('admin123')
            conn.execute('''
                INSERT INTO users (name, student_id, email, password_hash, role, department, academic_year)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', ('Faculty Administrator', 'ADMIN-001', admin_email, password_hash, 'admin', 'Academic Analytics', 'Staff'))
            conn.commit()
    finally:
        conn.close()
