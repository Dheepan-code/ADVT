from database.db import get_db_connection
from datetime import date

class WellnessRecord:
    @staticmethod
    def create(user_id, age, gender, sleep_hours, study_hours, screen_time, 
               exercise_days, stress_level, mood, academic_performance, attendance, survey_date=None):
        """Inserts a new wellness survey record."""
        if not survey_date:
            survey_date = date.today().isoformat()
            
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO wellness_records 
                (user_id, age, gender, sleep_hours, study_hours, screen_time, 
                 exercise_days, stress_level, mood, academic_performance, attendance, survey_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, age, gender, sleep_hours, study_hours, screen_time,
                  exercise_days, stress_level, mood, academic_performance, attendance, survey_date))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    @staticmethod
    def get_latest_by_user(user_id):
        """Retrieves the latest wellness submission for a given student."""
        conn = get_db_connection()
        try:
            record = conn.execute('''
                SELECT * FROM wellness_records 
                WHERE user_id = ? 
                ORDER BY created_at DESC, id DESC 
                LIMIT 1
            ''', (user_id,)).fetchone()
            return dict(record) if record else None
        finally:
            conn.close()

    @staticmethod
    def get_history_by_user(user_id):
        """Retrieves all wellness records for a given student chronologically."""
        conn = get_db_connection()
        try:
            records = conn.execute('''
                SELECT * FROM wellness_records 
                WHERE user_id = ? 
                ORDER BY survey_date ASC, created_at ASC, id ASC
            ''', (user_id,)).fetchall()
            return [dict(r) for r in records]
        finally:
            conn.close()

    @staticmethod
    def get_count_by_user(user_id):
        """Returns the total number of survey submissions for a given student."""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT COUNT(*) as count FROM wellness_records WHERE user_id = ?', (user_id,)).fetchone()
            return row['count'] if row else 0
        finally:
            conn.close()
