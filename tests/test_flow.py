import os
import unittest
import pandas as pd
from app import create_app
from database.db import init_db, get_db_connection
from models.user import User
from models.wellness import WellnessRecord
from services.data_cleaning import DataCleaningService
from services.statistics import StatisticsService

class WellnessAppTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_database_init_and_admin_seed(self):
        """Verify DB initialization and admin seeding."""
        admin = User.get_by_email('admin@university.edu')
        self.assertIsNotNone(admin)
        self.assertEqual(admin['role'], 'admin')
        self.assertTrue(User.verify_password(admin['password_hash'], 'admin123'))

    def test_student_registration_survey_and_personal_api(self):
        """Verify student registration, survey submission, dashboard, and charts API."""
        test_email = 'student_e2e@test.edu'
        
        # 1. Register student
        reg_res = self.client.post('/register', data={
            'name': 'E2E Student',
            'student_id': 'STU-999',
            'email': test_email,
            'password': 'password123',
            'confirm_password': 'password123',
            'department': 'Computer Science',
            'academic_year': '3rd Year'
        }, follow_redirects=True)
        self.assertEqual(reg_res.status_code, 200)

        # 2. Submit Survey
        survey_res = self.client.post('/personal/survey', data={
            'age': '21',
            'gender': 'Female',
            'sleep_hours': '7.5',
            'study_hours': '5.5',
            'screen_time': '4.5',
            'exercise_days': '4',
            'stress_level': '4',
            'mood': 'Happy',
            'academic_performance': '9.2',
            'attendance': '94.0',
            'survey_date': '2026-08-31'
        }, follow_redirects=True)
        self.assertEqual(survey_res.status_code, 200)
        self.assertIn(b'7.5', survey_res.data) # sleep hours in dashboard

        # 3. Personal Charts API
        api_res = self.client.get('/api/personal/charts')
        self.assertEqual(api_res.status_code, 200)
        json_data = api_res.get_json()
        self.assertTrue(json_data['has_data'])
        self.assertEqual(json_data['lifestyle_chart']['student_values'][0], 7.5)
        self.assertEqual(len(json_data['radar_chart']['r']), 6)
        self.assertEqual(len(json_data['history_chart']['dates']), 1)

        # 4. Submit Second Survey (simulate second week trendline)
        survey_res_2 = self.client.post('/personal/survey', data={
            'age': '21',
            'gender': 'Female',
            'sleep_hours': '8.0',
            'study_hours': '6.0',
            'screen_time': '3.5',
            'exercise_days': '5',
            'stress_level': '3',
            'mood': 'Calm',
            'academic_performance': '9.4',
            'attendance': '96.0',
            'survey_date': '2026-09-07'
        }, follow_redirects=True)
        self.assertEqual(survey_res_2.status_code, 200)

        api_res_2 = self.client.get('/api/personal/charts')
        json_data_2 = api_res_2.get_json()
        self.assertEqual(len(json_data_2['history_chart']['dates']), 2)

    def test_pandas_data_cleaning_and_statistics(self):
        """Verify Pandas data cleaning and statistics computation on sample CSV."""
        sample_path = os.path.join(self.app.root_path, 'data', 'sample_wellness_data.csv')
        self.assertTrue(os.path.exists(sample_path))
        
        df_raw = pd.read_csv(sample_path)
        self.assertGreaterEqual(len(df_raw), 250)
        
        clean_df, report = DataCleaningService.inspect_and_clean(df_raw)
        self.assertEqual(report['clean_records'], len(clean_df))
        self.assertEqual(report['data_health_score'], 100.0)
        
        kpis = StatisticsService.calculate_group_kpis(clean_df)
        self.assertEqual(kpis['total_students'], 250)
        self.assertGreater(kpis['avg_sleep'], 0)
        
        hist = StatisticsService.get_sleep_distribution_chart(clean_df)
        self.assertGreater(len(hist['values']), 0)
        
        stress_bar = StatisticsService.get_stress_by_category_chart(clean_df)
        self.assertGreater(len(stress_bar['categories']), 0)
        
        scatter = StatisticsService.get_study_vs_gpa_scatter_chart(clean_df)
        self.assertGreater(len(scatter['x']), 0)
        self.assertGreater(len(scatter['trend_x']), 0)
        
        heatmap = StatisticsService.get_correlation_heatmap(clean_df)
        self.assertEqual(len(heatmap['labels']), 7)
        self.assertEqual(len(heatmap['z']), 7)

    def test_admin_flow_and_group_analytics_api(self):
        """Verify Admin login, CSV load sample, Group Dashboard and Filtered API."""
        # 1. Admin Login
        login_res = self.client.post('/login', data={
            'email': 'admin@university.edu',
            'password': 'admin123'
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        
        # 2. 1-Click Load Sample Dataset
        sample_res = self.client.get('/admin/load-sample', follow_redirects=True)
        self.assertEqual(sample_res.status_code, 200)
        self.assertIn(b'Automated Pandas Data Quality Summary', sample_res.data)
        self.assertIn(b'250', sample_res.data)
        
        # 3. Group Dashboard
        dash_res = self.client.get('/admin/group-dashboard')
        self.assertEqual(dash_res.status_code, 200)
        self.assertIn(b'Cohort Group Analytics', dash_res.data)
        
        # 4. API Group Analytics (Unfiltered)
        api_res = self.client.get('/api/group/analytics')
        self.assertEqual(api_res.status_code, 200)
        json_data = api_res.get_json()
        self.assertTrue(json_data['success'])
        self.assertEqual(json_data['total_count'], 250)
        
        # 5. API Group Analytics (Filtered by Gender and Academic Year)
        filter_res = self.client.get('/api/group/analytics?gender=Female&academic_year=3rd%20Year')
        self.assertEqual(filter_res.status_code, 200)
        filter_data = filter_res.get_json()
        self.assertTrue(filter_data['success'])
        self.assertLess(filter_data['filtered_count'], 250)
        self.assertGreater(filter_data['filtered_count'], 0)

if __name__ == '__main__':
    unittest.main()
