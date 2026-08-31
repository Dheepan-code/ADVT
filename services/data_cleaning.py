import pandas as pd
import numpy as np

class DataCleaningService:
    @staticmethod
    def inspect_and_clean(df_raw):
        """
        Inspects an uploaded Pandas DataFrame for data quality issues:
        - Missing values count per column
        - Duplicate records count
        - Data types classification (numeric / categorical)
        - Range validation and invalid records flagging
        
        Returns:
            clean_df: DataFrame with valid, cleaned records
            quality_report: Dictionary with comprehensive quality summary
        """
        total_records = len(df_raw)
        total_columns = len(df_raw.columns)
        
        # 1. Normalize column names (strip whitespace, lowercase/standardize)
        col_mapping = {}
        for col in df_raw.columns:
            normalized = col.strip().replace(" ", "_")
            lower = normalized.lower()
            if 'sleep' in lower:
                col_mapping[col] = 'Sleep_Hours'
            elif 'study' in lower:
                col_mapping[col] = 'Study_Hours'
            elif 'screen' in lower:
                col_mapping[col] = 'Screen_Time'
            elif 'exercise' in lower:
                col_mapping[col] = 'Exercise_Days'
            elif 'stress' in lower:
                col_mapping[col] = 'Stress_Level'
            elif 'mood' in lower:
                col_mapping[col] = 'Mood'
            elif 'year' in lower:
                col_mapping[col] = 'Academic_Year'
            elif 'gpa' in lower or 'performance' in lower or 'academic' in lower:
                col_mapping[col] = 'Academic_Performance'
            elif 'attendance' in lower:
                col_mapping[col] = 'Attendance'
            elif 'gender' in lower or 'sex' in lower:
                col_mapping[col] = 'Gender'
            elif 'department' in lower or 'dept' in lower or 'major' in lower:
                col_mapping[col] = 'Department'
            elif 'age' in lower:
                col_mapping[col] = 'Age'
            elif 'student' in lower or 'id' in lower:
                col_mapping[col] = 'Student_ID'
            else:
                col_mapping[col] = normalized

        df = df_raw.rename(columns=col_mapping)

        # 2. Check Missing Values
        missing_counts = df.isnull().sum().to_dict()
        total_missing = int(df.isnull().sum().sum())
        missing_by_col = {col: int(cnt) for col, cnt in missing_counts.items() if cnt > 0}

        # 3. Check Duplicate Rows
        duplicate_count = int(df.duplicated().sum())

        # 4. Check Data Types
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = [c for c in df.columns if c not in numeric_cols]
        
        # Convert numeric columns where possible
        target_numeric = ['Age', 'Sleep_Hours', 'Study_Hours', 'Screen_Time', 
                          'Exercise_Days', 'Stress_Level', 'Academic_Performance', 'Attendance']
        
        for col in target_numeric:
            if col in df.columns and col in df:
                df[col] = pd.to_numeric(df[col], errors='coerce')
                if col not in numeric_cols:
                    numeric_cols.append(col)
                if col in categorical_cols:
                    categorical_cols.remove(col)

        # 5. Range and Invalid Value Validation
        invalid_mask = pd.Series(False, index=df.index)
        invalid_breakdown = {}

        if 'Sleep_Hours' in df.columns:
            invalid_sleep = (df['Sleep_Hours'] < 0) | (df['Sleep_Hours'] > 24) | df['Sleep_Hours'].isna()
            invalid_breakdown['Sleep_Hours (<0 or >24)'] = int(invalid_sleep.sum())
            invalid_mask = invalid_mask | invalid_sleep

        if 'Study_Hours' in df.columns:
            invalid_study = (df['Study_Hours'] < 0) | (df['Study_Hours'] > 24) | df['Study_Hours'].isna()
            invalid_breakdown['Study_Hours (<0 or >24)'] = int(invalid_study.sum())
            invalid_mask = invalid_mask | invalid_study

        if 'Screen_Time' in df.columns:
            invalid_screen = (df['Screen_Time'] < 0) | (df['Screen_Time'] > 24) | df['Screen_Time'].isna()
            invalid_breakdown['Screen_Time (<0 or >24)'] = int(invalid_screen.sum())
            invalid_mask = invalid_mask | invalid_screen

        if 'Exercise_Days' in df.columns:
            invalid_exercise = (df['Exercise_Days'] < 0) | (df['Exercise_Days'] > 7) | df['Exercise_Days'].isna()
            invalid_breakdown['Exercise_Days (<0 or >7)'] = int(invalid_exercise.sum())
            invalid_mask = invalid_mask | invalid_exercise

        if 'Stress_Level' in df.columns:
            invalid_stress = (df['Stress_Level'] < 1) | (df['Stress_Level'] > 10) | df['Stress_Level'].isna()
            invalid_breakdown['Stress_Level (<1 or >10)'] = int(invalid_stress.sum())
            invalid_mask = invalid_mask | invalid_stress

        if 'Attendance' in df.columns:
            invalid_attendance = (df['Attendance'] < 0) | (df['Attendance'] > 100) | df['Attendance'].isna()
            invalid_breakdown['Attendance (<0% or >100%)'] = int(invalid_attendance.sum())
            invalid_mask = invalid_mask | invalid_attendance

        if 'Academic_Performance' in df.columns:
            invalid_gpa = (df['Academic_Performance'] < 0) | (df['Academic_Performance'] > 10) | df['Academic_Performance'].isna()
            invalid_breakdown['Academic_Performance (<0 or >10)'] = int(invalid_gpa.sum())
            invalid_mask = invalid_mask | invalid_gpa

        invalid_count = int(invalid_mask.sum())

        # Cleaned dataset: drop duplicates and invalid records
        clean_df = df[~invalid_mask].drop_duplicates().copy()
        clean_records = len(clean_df)

        quality_report = {
            'total_records': total_records,
            'total_columns': total_columns,
            'clean_records': clean_records,
            'total_missing': total_missing,
            'missing_by_column': missing_by_col,
            'duplicate_rows': duplicate_count,
            'invalid_count': invalid_count,
            'invalid_breakdown': {k: v for k, v in invalid_breakdown.items() if v > 0},
            'numeric_columns': numeric_cols,
            'categorical_columns': categorical_cols,
            'data_health_score': round((clean_records / total_records * 100) if total_records > 0 else 0, 1)
        }

        return clean_df, quality_report
