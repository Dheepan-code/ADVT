from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.wellness import WellnessRecord
from models.user import User
from routes.auth import login_required
from datetime import date

personal_bp = Blueprint('personal', __name__, url_prefix='/personal')

@personal_bp.route('/dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    user = User.get_by_id(user_id)
    latest_record = WellnessRecord.get_latest_by_user(user_id)
    history = WellnessRecord.get_history_by_user(user_id)
    
    return render_template(
        'personal_dashboard.html',
        user=user,
        record=latest_record,
        history_count=len(history) if history else 0
    )

@personal_bp.route('/survey', methods=['GET', 'POST'])
@login_required
def survey():
    user_id = session.get('user_id')
    user = User.get_by_id(user_id)

    if request.method == 'POST':
        try:
            age = int(request.form.get('age', 20))
            gender = request.form.get('gender', 'Female')
            sleep_hours = float(request.form.get('sleep_hours', 7.0))
            study_hours = float(request.form.get('study_hours', 4.0))
            screen_time = float(request.form.get('screen_time', 5.0))
            exercise_days = int(request.form.get('exercise_days', 3))
            stress_level = int(request.form.get('stress_level', 5))
            mood = request.form.get('mood', 'Neutral')
            academic_performance = float(request.form.get('academic_performance', 8.0))
            attendance = float(request.form.get('attendance', 85.0))
            survey_date = request.form.get('survey_date') or date.today().isoformat()

            # Validations
            if not (0 <= sleep_hours <= 24):
                flash('Sleep hours must be between 0 and 24.', 'danger')
                return render_template('survey.html', user=user, form=request.form)
            if not (0 <= study_hours <= 24):
                flash('Study hours must be between 0 and 24.', 'danger')
                return render_template('survey.html', user=user, form=request.form)
            if not (0 <= screen_time <= 24):
                flash('Screen time must be between 0 and 24.', 'danger')
                return render_template('survey.html', user=user, form=request.form)
            if not (0 <= exercise_days <= 7):
                flash('Exercise days must be between 0 and 7.', 'danger')
                return render_template('survey.html', user=user, form=request.form)
            if not (1 <= stress_level <= 10):
                flash('Stress level must be between 1 and 10.', 'danger')
                return render_template('survey.html', user=user, form=request.form)
            if not (0 <= academic_performance <= 10):
                flash('Academic performance (GPA) must be between 0 and 10.', 'danger')
                return render_template('survey.html', user=user, form=request.form)
            if not (0 <= attendance <= 100):
                flash('Attendance must be between 0% and 100%.', 'danger')
                return render_template('survey.html', user=user, form=request.form)

            # Insert record
            WellnessRecord.create(
                user_id=user_id,
                age=age,
                gender=gender,
                sleep_hours=sleep_hours,
                study_hours=study_hours,
                screen_time=screen_time,
                exercise_days=exercise_days,
                stress_level=stress_level,
                mood=mood,
                academic_performance=academic_performance,
                attendance=attendance,
                survey_date=survey_date
            )

            flash('Your wellness survey has been recorded successfully!', 'success')
            return redirect(url_for('personal.dashboard'))

        except ValueError as e:
            flash(f'Invalid numerical value provided: {str(e)}', 'danger')
            return render_template('survey.html', user=user, form=request.form)
        except Exception as e:
            flash(f'An error occurred saving your survey: {str(e)}', 'danger')
            return render_template('survey.html', user=user, form=request.form)

    # Prepopulate with latest record if available
    latest_record = WellnessRecord.get_latest_by_user(user_id)
    return render_template('survey.html', user=user, record=latest_record, today=date.today().isoformat())
