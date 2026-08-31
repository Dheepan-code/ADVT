# Student Mental Wellness & Lifestyle Analytics Dashboard

**Interactive Data Visualization for Student Lifestyle and Wellness Analysis**  
*Advanced Data Visualization Technology (ADVT) — Phase 1 Project Review (40% Deliverable)*

---

## 1. Problem Statement
Collegiate students encounter rigorous academic demands, irregular sleep cycles, extended screen time, and fluctuating stress levels. While university wellness services collect various self-reported datasets, students rarely receive immediate, intuitive visual feedback on their lifestyle balance, nor do academic administrators have interactive population-level slicing tools to diagnose cohort-wide wellness trends before burnout occurs.

---

## 2. Project Objectives
- **Empower Students:** Provide an interactive self-reporting portal that translates individual daily habits into multi-dimensional radar profiles, benchmark comparisons, and longitudinal trendlines.
- **Enable Administrative Insight:** Allow faculty and counselors to ingest cohort CSV records, audit data quality through automated Pandas data validation, and analyze population correlations dynamically.
- **Interactive Visual Analytics:** Bridge raw statistics with intuitive, reactive Plotly.js visualizations without full-page reloads.

---

## 3. Technology Stack

| Layer | Technology |
|---|---|
| **Frontend UI** | HTML5, CSS3, Vanilla JavaScript, Bootstrap 5.3, Bootstrap Icons |
| **Data Visualizations** | Plotly.js 2.35.2 |
| **Backend Framework** | Python 3.14+, Flask 3.1 |
| **Data Processing** | Pandas 3.0, NumPy 2.5 |
| **Database** | SQLite (with seamless MySQL DDL compatibility) |
| **Authentication** | Werkzeug Security (PBKDF2 SHA-256 password hashing) |

---

## 4. Current Phase: 40% Prototype Foundation

The following core modules are fully implemented and functional for the first project review:

```
student-wellness-dashboard/
├── app.py                      # Flask application factory, routes & error handling
├── config.py                   # Centralized configuration (Secret key, paths, limits)
├── requirements.txt            # Python dependencies
├── .env.example                # Sample environment configuration
├── README.md                   # Comprehensive project documentation
│
├── database/
│   ├── schema.sql              # Relational SQL schema (users, wellness_records)
│   └── db.py                   # SQLite connection manager with auto-init & admin seeding
│
├── models/
│   ├── user.py                 # User authentication, CRUD, and password hashing
│   └── wellness.py             # Wellness survey model & history queries
│
├── routes/
│   ├── auth.py                 # Student registration, login, logout, role guards
│   ├── personal.py             # Personal dashboard & survey submission forms
│   ├── admin.py                # Admin CSV upload, data quality audit, group views
│   └── api.py                  # Dynamic JSON APIs for Plotly visual rendering & AJAX filters
│
├── services/
│   ├── data_cleaning.py        # Pandas validation: null counts, deduplication, range checks
│   └── statistics.py           # Group KPI computation, histograms, scatter regressions, heatmaps
│
├── templates/
│   ├── base.html               # Base layout, navbar, alerts, Plotly CDN
│   ├── index.html              # Landing page highlighting the 3 core pillars
│   ├── login.html              # Authentication page with 1-click admin demo button
│   ├── register.html           # Student registration page
│   ├── survey.html             # Multi-step Wellness Survey with live range feedback
│   ├── personal_dashboard.html # 6 Personal KPI cards + 3 Plotly chart containers
│   ├── upload.html             # CSV file upload, preview table & data quality summary
│   └── group_dashboard.html    # Group KPI cards, filter slicers & 4 Plotly chart cards
│
├── static/
│   ├── css/
│   │   └── style.css           # Modern theme styling, glassmorphism, KPI cards
│   └── js/
│       ├── main.js             # General UI toasts and interactions
│       ├── personal.js         # Student Plotly charts (Bar, Radar, History Timeline)
│       └── group.js            # Cohort Plotly charts & dynamic AJAX filter handlers
│
└── data/
    └── sample_wellness_data.csv # 250 realistic student synthetic records
```

---

## 5. Visualizations & Analytical Techniques Implemented

### Personal Analytics Visualizations
1. **Lifestyle Balance vs Recommended Benchmark (Grouped Bar Chart):** Compares student's daily sleep, study, screen time, and exercise frequency against collegiate wellness guidelines.
2. **6-Dimension Personal Wellness Index (Scatterpolar Radar Chart):** Normalizes six wellness factors (Sleep Balance, Study Habits, Screen Moderation, Physical Activity, Stress Resilience, Academic Score) on a 0–10 scale.
3. **Longitudinal History Trend (Multi-Line Timeline):** Plots chronological survey entries showing stress trajectory, sleep duration, and GPA over time.

### Group Cohort Visualizations
1. **Sleep Hours Distribution (Histogram + Mean Line):** Analyzes cohort sleep frequency with an overlaid statistical mean marker.
2. **Average Stress Level by Academic Year (Category Bar Chart):** Dissects stress intensity across 1st Year, 2nd Year, 3rd Year, and 4th Year cohorts.
3. **Study Hours vs GPA Correlation (Scatter Plot + Trendline):** Evaluates academic returns on study duration with automated linear regression and Pearson correlation coefficient ($r$).
4. **Lifestyle & Wellness Correlation Matrix (Heatmap):** Computes pairwise Pearson correlation values across all continuous variables (Sleep, Study, Screen Time, Exercise, Stress, GPA, Attendance).

---

## 6. How to Run Locally

### Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- Pip / Virtualenv

### Step-by-Step Setup
```bash
# 1. Clone or navigate to the project directory
cd /Users/DHEEPAN/Documents/ADVT_40

# 2. Activate virtual environment
source venv/bin/activate

# 3. (Optional) Install dependencies if running in a new environment
pip install -r requirements.txt

# 4. Start the Flask application
python3 app.py
```

Open your browser and navigate to: **`http://127.0.0.1:5000`**

### Pre-Configured Demo Credentials
- **Admin Account (Group Analytics & CSV Upload):**
  - Email: `admin@university.edu`
  - Password: `admin123`
  - *(Or use the "Quick Fill Admin Demo Credentials" button on the Sign-In page)*
- **Student Account (Personal Survey & Dashboard):**
  - Register any student email (e.g. `alice@student.edu`) via the Register page.

---

## 7. Faculty Demonstration Walkthrough

### Scenario A — Student Self-Reporting Flow
1. Click **"Register as Student"** on the landing page or navbar.
2. Enter student details (e.g., Alice Smith, Computer Science, 3rd Year).
3. The system automatically logs the student in and opens **"My Wellness Survey"**.
4. Adjust the interactive sliders (Sleep: 7.5h, Study: 6.0h, Screen: 4.5h, Exercise: 4 days, Stress: Level 4, Mood: Happy, GPA: 8.8, Attendance: 92%).
5. Click **"Save Wellness Survey & View Analytics"**.
6. Observe the **6 KPI cards** update and the **3 Plotly charts** (Bar, Radar, History) render instantly.
7. Click **"Update Survey"**, change values to simulate a second week, and verify the history trendline updates with connected data points.

### Scenario B — Group Analytics & CSV Pipeline Flow
1. Log in using the **Admin Account** (`admin@university.edu` / `admin123`).
2. Navigate to **"CSV Data Upload"**.
3. Click **"1-Click Ingest 250 Demo Records"** (or upload custom CSV).
4. Review the **Automated Pandas Data Quality Summary** (missing values, deduplication, valid counts) and the first 10 rows preview.
5. Click **"Proceed to Group Dashboard"**.
6. Inspect the **6 Dynamic Group KPI cards** and the **4 interactive Plotly charts**.
7. Test the **Gender** and **Academic Year** filter slicers (e.g. Filter to "Female" and "3rd Year").
8. Verify that KPIs and charts update dynamically via AJAX without full-page reloads.

---

## 8. Future Roadmap (Phase 2 Modules)
- **Personal vs Cohort Comparison:** Overlay personal student radar profile directly on top of class averages.
- **Predictive Lifestyle Scoring:** Machine learning model for early burnout risk forecasting.
- **Automated Anomaly Detection:** Flagging outlier drops in attendance or sudden stress spikes.
- **Exportable PDF Health Summary:** 1-click printable summary for counseling center appointments.
- **MySQL Production Migration:** Direct connector configuration for multi-node deployments.
