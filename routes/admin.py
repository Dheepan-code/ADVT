from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from routes.auth import admin_required
from services.data_cleaning import DataCleaningService
from services.statistics import StatisticsService
import pandas as pd
import os
from werkzeug.utils import secure_filename

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def get_active_dataset():
    """Retrieves the currently loaded dataset as a Pandas DataFrame."""
    session_file = session.get('uploaded_csv_path')
    if session_file and os.path.exists(session_file):
        try:
            return pd.read_csv(session_file)
        except Exception:
            pass
            
    # Fallback to default sample CSV if available
    sample_path = os.path.join(current_app.root_path, 'data', 'sample_wellness_data.csv')
    if os.path.exists(sample_path):
        return pd.read_csv(sample_path)
        
    return pd.DataFrame()

@admin_bp.route('/upload', methods=['GET', 'POST'])
@admin_required
def upload():
    preview_data = None
    quality_report = None
    columns_info = None

    if request.method == 'POST':
        file = request.files.get('file')
        if not file or file.filename == '':
            flash('No file selected. Please select a CSV file.', 'warning')
            return redirect(request.url)

        if not file.filename.lower().endswith('.csv'):
            flash('Only CSV files are supported.', 'danger')
            return redirect(request.url)

        try:
            filename = secure_filename(file.filename)
            upload_dir = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_dir, exist_ok=True)
            saved_path = os.path.join(upload_dir, filename)
            file.save(saved_path)

            df_raw = pd.read_csv(saved_path)
            clean_df, quality_report = DataCleaningService.inspect_and_clean(df_raw)

            # Save clean dataset back
            clean_df.to_csv(saved_path, index=False)
            session['uploaded_csv_path'] = saved_path
            session['uploaded_filename'] = filename

            preview_data = clean_df.head(10).to_dict(orient='records')
            columns_info = clean_df.dtypes.astype(str).to_dict()

            flash(f'File "{filename}" uploaded and cleaned successfully! ({len(clean_df)} records loaded)', 'success')
            return render_template(
                'upload.html',
                preview_data=preview_data,
                quality_report=quality_report,
                columns_info=columns_info,
                filename=filename,
                headers=list(clean_df.columns)
            )

        except Exception as e:
            flash(f'Error processing CSV file: {str(e)}', 'danger')
            return redirect(request.url)

    # Check if an existing dataset is already in session
    session_file = session.get('uploaded_csv_path')
    if session_file and os.path.exists(session_file):
        try:
            df = pd.read_csv(session_file)
            clean_df, quality_report = DataCleaningService.inspect_and_clean(df)
            preview_data = clean_df.head(10).to_dict(orient='records')
            columns_info = clean_df.dtypes.astype(str).to_dict()
            return render_template(
                'upload.html',
                preview_data=preview_data,
                quality_report=quality_report,
                columns_info=columns_info,
                filename=session.get('uploaded_filename', 'sample_wellness_data.csv'),
                headers=list(clean_df.columns)
            )
        except Exception:
            pass

    return render_template('upload.html')

@admin_bp.route('/load-sample')
@admin_required
def load_sample():
    """Loads the pre-generated synthetic sample dataset."""
    sample_path = os.path.join(current_app.root_path, 'data', 'sample_wellness_data.csv')
    if not os.path.exists(sample_path):
        flash('Sample dataset not found. Generating default data...', 'warning')
        return redirect(url_for('admin.upload'))

    try:
        df_raw = pd.read_csv(sample_path)
        clean_df, quality_report = DataCleaningService.inspect_and_clean(df_raw)
        
        session['uploaded_csv_path'] = sample_path
        session['uploaded_filename'] = 'sample_wellness_data.csv (Demo Dataset)'
        
        flash('Synthetic Demo Dataset (250 student records) loaded successfully!', 'success')
        return redirect(url_for('admin.upload'))
    except Exception as e:
        flash(f'Failed to load sample dataset: {str(e)}', 'danger')
        return redirect(url_for('admin.upload'))

@admin_bp.route('/group-dashboard')
@admin_required
def group_dashboard():
    df = get_active_dataset()
    kpis = StatisticsService.calculate_group_kpis(df)
    
    # Get distinct categories for filters
    gender_options = sorted(df['Gender'].dropna().unique().tolist()) if 'Gender' in df.columns else []
    year_options = sorted(df['Academic_Year'].dropna().unique().tolist()) if 'Academic_Year' in df.columns else []
    
    return render_template(
        'group_dashboard.html',
        kpis=kpis,
        gender_options=gender_options,
        year_options=year_options,
        filename=session.get('uploaded_filename', 'Default Sample Dataset')
    )
