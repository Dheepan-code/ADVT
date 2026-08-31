from flask import Blueprint, jsonify, request, session, current_app
from models.wellness import WellnessRecord
from services.statistics import StatisticsService
import pandas as pd
import os

api_bp = Blueprint('api', __name__, url_prefix='/api')

def get_active_dataset():
    session_file = session.get('uploaded_csv_path')
    if session_file and os.path.exists(session_file):
        try:
            return pd.read_csv(session_file)
        except Exception:
            pass
            
    sample_path = os.path.join(current_app.root_path, 'data', 'sample_wellness_data.csv')
    if os.path.exists(sample_path):
        return pd.read_csv(sample_path)
        
    return pd.DataFrame()

@api_bp.route('/personal/charts')
def personal_charts():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    latest = WellnessRecord.get_latest_by_user(user_id)
    history = WellnessRecord.get_history_by_user(user_id)

    if not latest:
        return jsonify({
            'has_data': False,
            'message': 'No wellness survey submitted yet.'
        })

    # 1. Lifestyle Balance vs Recommended
    lifestyle_chart = {
        'categories': ['Sleep (hrs)', 'Study (hrs)', 'Screen Time (hrs)', 'Exercise (days/wk)'],
        'student_values': [
            latest.get('sleep_hours', 0),
            latest.get('study_hours', 0),
            latest.get('screen_time', 0),
            latest.get('exercise_days', 0)
        ],
        'recommended_values': [8.0, 5.0, 4.0, 4.0]
    }

    # 2. Personal 6-Dimension Radar Index (Normalized 0-10)
    sleep_score = min(10.0, (latest.get('sleep_hours', 0) / 8.0) * 10.0)
    study_score = min(10.0, (latest.get('study_hours', 0) / 6.0) * 10.0)
    screen_score = max(0.0, min(10.0, 10.0 - (latest.get('screen_time', 0) * 0.8)))
    exercise_score = min(10.0, (latest.get('exercise_days', 0) / 7.0) * 10.0)
    stress_resilience = max(0.0, min(10.0, 11.0 - latest.get('stress_level', 5)))
    academic_score = min(10.0, latest.get('academic_performance', 0))

    radar_chart = {
        'r': [
            round(sleep_score, 1),
            round(study_score, 1),
            round(screen_score, 1),
            round(exercise_score, 1),
            round(stress_resilience, 1),
            round(academic_score, 1)
        ],
        'theta': [
            'Sleep Balance',
            'Study Habits',
            'Screen Moderation',
            'Physical Activity',
            'Stress Resilience',
            'Academic Performance'
        ]
    }

    # 3. Personal History Timeline
    history_chart = {
        'dates': [r.get('survey_date') or f"Survey {idx+1}" for idx, r in enumerate(history)],
        'stress_levels': [r.get('stress_level') for r in history],
        'sleep_hours': [r.get('sleep_hours') for r in history],
        'gpa_scores': [r.get('academic_performance') for r in history]
    }

    return jsonify({
        'has_data': True,
        'lifestyle_chart': lifestyle_chart,
        'radar_chart': radar_chart,
        'history_chart': history_chart,
        'history_count': len(history)
    })

@api_bp.route('/group/analytics')
def group_analytics():
    gender = request.args.get('gender', 'All')
    academic_year = request.args.get('academic_year', 'All')

    df = get_active_dataset()
    if df.empty:
        return jsonify({
            'success': False,
            'message': 'No dataset available. Please upload a CSV file.'
        }), 404

    # Apply filters
    filtered_df = StatisticsService.apply_filters(df, gender=gender, academic_year=academic_year)

    # Compute KPIs
    kpis = StatisticsService.calculate_group_kpis(filtered_df)

    # Compute Charts
    sleep_hist = StatisticsService.get_sleep_distribution_chart(filtered_df)
    stress_by_cat = StatisticsService.get_stress_by_category_chart(filtered_df, group_col='Academic_Year')
    study_gpa_scatter = StatisticsService.get_study_vs_gpa_scatter_chart(filtered_df)
    correlation_heatmap = StatisticsService.get_correlation_heatmap(filtered_df)

    return jsonify({
        'success': True,
        'filtered_count': len(filtered_df),
        'total_count': len(df),
        'kpis': kpis,
        'charts': {
            'sleep_distribution': sleep_hist,
            'stress_by_year': stress_by_cat,
            'study_vs_gpa': study_gpa_scatter,
            'correlation_heatmap': correlation_heatmap
        }
    })
