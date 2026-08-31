import pandas as pd
import numpy as np

class StatisticsService:
    @staticmethod
    def calculate_group_kpis(df):
        """Calculates dynamic KPI metrics from the given DataFrame."""
        if df.empty:
            return {
                'total_students': 0,
                'avg_sleep': 0.0,
                'avg_stress': 0.0,
                'avg_study': 0.0,
                'avg_screen_time': 0.0,
                'avg_exercise': 0.0,
                'avg_gpa': 0.0,
                'avg_attendance': 0.0
            }

        total_students = len(df)
        avg_sleep = round(float(df['Sleep_Hours'].mean()), 1) if 'Sleep_Hours' in df.columns else 0.0
        avg_stress = round(float(df['Stress_Level'].mean()), 1) if 'Stress_Level' in df.columns else 0.0
        avg_study = round(float(df['Study_Hours'].mean()), 1) if 'Study_Hours' in df.columns else 0.0
        avg_screen = round(float(df['Screen_Time'].mean()), 1) if 'Screen_Time' in df.columns else 0.0
        avg_exercise = round(float(df['Exercise_Days'].mean()), 1) if 'Exercise_Days' in df.columns else 0.0
        avg_gpa = round(float(df['Academic_Performance'].mean()), 2) if 'Academic_Performance' in df.columns else 0.0
        avg_attendance = round(float(df['Attendance'].mean()), 1) if 'Attendance' in df.columns else 0.0

        return {
            'total_students': total_students,
            'avg_sleep': avg_sleep,
            'avg_stress': avg_stress,
            'avg_study': avg_study,
            'avg_screen_time': avg_screen,
            'avg_exercise': avg_exercise,
            'avg_gpa': avg_gpa,
            'avg_attendance': avg_attendance
        }

    @staticmethod
    def get_sleep_distribution_chart(df):
        """Generates Sleep Hours distribution data for Plotly Histogram."""
        if df.empty or 'Sleep_Hours' not in df.columns:
            return {'values': [], 'mean': 0}
        
        sleep_series = df['Sleep_Hours'].dropna().tolist()
        mean_val = round(float(np.mean(sleep_series)), 2) if sleep_series else 0
        return {
            'values': sleep_series,
            'mean': mean_val
        }

    @staticmethod
    def get_stress_by_category_chart(df, group_col='Academic_Year'):
        """Generates Average Stress grouped by category (Academic Year)."""
        if df.empty or 'Stress_Level' not in df.columns:
            return {'categories': [], 'values': []}

        if group_col in df.columns and df[group_col].nunique() > 1:
            grouped = df.groupby(group_col)['Stress_Level'].mean().reset_index()
            # Sort naturally if academic year
            order_map = {'1st Year': 1, '2nd Year': 2, '3rd Year': 3, '4th Year': 4, 'Graduate': 5}
            grouped['sort_key'] = grouped[group_col].map(lambda x: order_map.get(str(x), 99))
            grouped = grouped.sort_values('sort_key')
            
            categories = grouped[group_col].astype(str).tolist()
            values = [round(float(v), 2) for v in grouped['Stress_Level'].tolist()]
            return {'categories': categories, 'values': values, 'group_name': group_col}
        else:
            # Fallback: overall stress levels 1 to 10 counts
            counts = df['Stress_Level'].value_counts().sort_index()
            categories = [f"Level {k}" for k in counts.index.tolist()]
            values = [int(v) for v in counts.values.tolist()]
            return {'categories': categories, 'values': values, 'group_name': 'Stress Level Frequency'}

    @staticmethod
    def get_study_vs_gpa_scatter_chart(df):
        """Generates Scatter Plot data with linear trendline for Study Hours vs Academic Performance (GPA)."""
        if df.empty or 'Study_Hours' not in df.columns or 'Academic_Performance' not in df.columns:
            return {'x': [], 'y': [], 'genders': [], 'years': [], 'trend_x': [], 'trend_y': [], 'r_value': 0}

        valid_df = df.dropna(subset=['Study_Hours', 'Academic_Performance']).copy()
        if len(valid_df) < 2:
            return {'x': [], 'y': [], 'genders': [], 'years': [], 'trend_x': [], 'trend_y': [], 'r_value': 0}

        x = valid_df['Study_Hours'].tolist()
        y = valid_df['Academic_Performance'].tolist()
        genders = valid_df['Gender'].tolist() if 'Gender' in valid_df.columns else ['N/A'] * len(x)
        years = valid_df['Academic_Year'].tolist() if 'Academic_Year' in valid_df.columns else ['N/A'] * len(x)

        # Calculate linear trendline (y = mx + c)
        x_arr = np.array(x, dtype=float)
        y_arr = np.array(y, dtype=float)
        
        # Pearson correlation
        r_matrix = np.corrcoef(x_arr, y_arr)
        r_val = round(float(r_matrix[0, 1]), 3) if not np.isnan(r_matrix[0, 1]) else 0.0

        if len(np.unique(x_arr)) > 1:
            slope, intercept = np.polyfit(x_arr, y_arr, 1)
            trend_x = [float(np.min(x_arr)), float(np.max(x_arr))]
            trend_y = [round(float(slope * tx + intercept), 2) for tx in trend_x]
        else:
            trend_x, trend_y = [], []

        return {
            'x': x,
            'y': y,
            'genders': genders,
            'years': years,
            'trend_x': trend_x,
            'trend_y': trend_y,
            'r_value': r_val
        }

    @staticmethod
    def get_correlation_heatmap(df):
        """Generates correlation matrix for numerical attributes."""
        numeric_candidates = [
            'Sleep_Hours', 'Study_Hours', 'Screen_Time', 
            'Exercise_Days', 'Stress_Level', 'Academic_Performance', 'Attendance'
        ]
        available_cols = [c for c in numeric_candidates if c in df.columns]
        
        if len(available_cols) < 2 or df.empty:
            return {'labels': [], 'z': []}

        corr_df = df[available_cols].corr().round(2)
        # Format labels nicely
        clean_labels = [c.replace('_', ' ') for c in available_cols]
        z_matrix = corr_df.values.tolist()

        return {
            'labels': clean_labels,
            'z': z_matrix
        }

    @staticmethod
    def apply_filters(df, gender=None, academic_year=None):
        """Filters DataFrame by Gender and Academic Year."""
        filtered_df = df.copy()
        if gender and gender != 'All' and 'Gender' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['Gender'] == gender]
        if academic_year and academic_year != 'All' and 'Academic_Year' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['Academic_Year'] == academic_year]
        return filtered_df
