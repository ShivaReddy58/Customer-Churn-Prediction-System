# RetainIQ AI — Customer Churn Prediction & Retention Management System

**RetainIQ AI** is a production-grade enterprise Customer Churn Prediction and Retention Management System built with **HTML5, CSS3, Vanilla JavaScript, Chart.js, Python Flask, MySQL, and Scikit-learn**.

---

## 🌟 System Overview

RetainIQ AI bridges the gap between machine learning intelligence and operational customer retention execution. The platform transforms raw customer churn predictions into operational retention cases, smart agent assignments, customer interaction logging, follow-up scheduling, and comprehensive business performance analytics.

```text
User Login
     ↓
Role Verification & RBAC
     ↓
Role-Specific Dashboard
     ↓
Customer Management
     ↓
Customer Churn Prediction (Scikit-learn Pipeline)
     ↓
Risk Classification (Critical / High / Medium / Low)
     ↓
Retention Priority Engine (Weighted Business Heuristic)
     ↓
Retention Case Creation & Auto-Assignment
     ↓
Agent Interaction Logging & Follow-ups
     ↓
Retention Outcomes (Retained / Churned)
     ↓
Analytics & Performance Reports
     ↓
Audit Log Verification
```

---

## 🛠 Technology Stack

### Frontend
- **Structure**: HTML5 Semantic Elements
- **Styling**: Vanilla CSS3 (Custom Design System, CSS Variables, Glassmorphism, Responsive Grid)
- **Client Logic**: Vanilla JavaScript (ES6+ Async/Await, Central REST API Client)
- **Visuals & Charts**: Chart.js & Font Awesome 6.5.1

### Backend
- **Language**: Python 3.10+
- **Framework**: Flask (Application Factory, Blueprints)
- **Database**: MySQL 8.0+
- **ORM & Integration**: Flask-SQLAlchemy + PyMySQL
- **Configuration**: python-dotenv (`.env`)

### Machine Learning
- **Framework**: Scikit-learn
- **Data Manipulation**: Pandas, NumPy
- **Persistence**: Joblib (`models/churn_pipeline.joblib`)
- **Algorithms Evaluated**: Logistic Regression, Random Forest, Gradient Boosting, Soft Voting Classifier
- **Preprocessing**: Scikit-learn `ColumnTransformer` with `SimpleImputer`, `StandardScaler`, and `OneHotEncoder`

### Security
- **Authentication**: Secure Flask Session Authentication (`credentials: "include"`)
- **Password Security**: Werkzeug `generate_password_hash()` and `check_password_hash()`
- **Authorization**: Server-side Role-Based Access Control (RBAC) & Permission Guards
- **Audit Logging**: Immutable action audit trails stored in MySQL

---

## 📁 Project Structure

```text
RetainIQ-AI/
│
├── app.py                      # Application Entry Point
├── app_factory.py              # Flask Application Factory & Route Registration
├── config.py                   # Configuration Loader from .env
├── extensions.py               # SQLAlchemy Database Instance
├── requirements.txt            # Python Dependencies
├── README.md                   # System Documentation
├── .env                        # Local Environment Config (ignored in git)
├── .env.example                # Example Configuration Template
├── .gitignore                  # Git Ignore Rules
│
├── database/
│   ├── schema.sql              # Complete MySQL DDL Schema
│   ├── seed.sql                # Initial Seed Data SQL
│   └── database_utils.py       # Connection & SQL Execution Utilities
│
├── models_db/                  # SQLAlchemy ORM Models
│   ├── __init__.py
│   ├── user.py
│   ├── role.py
│   ├── permission.py
│   ├── department.py
│   ├── customer.py
│   ├── prediction.py
│   ├── retention_case.py
│   ├── interaction.py
│   ├── followup.py
│   ├── offer.py
│   ├── notification.py
│   ├── model_version.py
│   ├── dataset_upload.py
│   ├── audit_log.py
│   └── system_setting.py
│
├── routes/                     # Flask REST API Blueprints
│   ├── __init__.py
│   ├── auth_routes.py
│   ├── user_routes.py
│   ├── customer_routes.py
│   ├── prediction_routes.py
│   ├── case_routes.py
│   ├── followup_routes.py
│   ├── analyst_routes.py
│   ├── analytics_routes.py
│   ├── notification_routes.py
│   ├── report_routes.py
│   └── admin_routes.py
│
├── services/                   # Core Business Logic Layer
│   ├── __init__.py
│   ├── auth_service.py
│   ├── permission_service.py
│   ├── customer_service.py
│   ├── prediction_service.py
│   ├── priority_service.py
│   ├── assignment_service.py
│   ├── case_service.py
│   ├── notification_service.py
│   ├── analytics_service.py
│   ├── report_service.py
│   └── audit_service.py
│
├── ml/                         # Machine Learning Pipeline
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── train.py
│   ├── evaluate.py
│   ├── predictor.py
│   ├── feature_analysis.py
│   └── model_manager.py
│
├── models/
│   ├── .gitkeep
│   ├── churn_pipeline.joblib   # Serialized Trained Pipeline
│   └── model_metadata.json    # Model Performance & Feature Metadata
│
├── uploads/
│   ├── datasets/               # Uploaded CSV Datasets
│   └── reports/                # Exported CSV Reports
│
├── static/                     # Static CSS & JS Assets
│   ├── css/
│   └── js/
│
├── templates/                  # Frontend HTML Views
│   ├── index.html
│   ├── login.html
│   ├── forgot-password.html
│   ├── admin/
│   ├── manager/
│   ├── analyst/
│   ├── agent/
│   ├── auditor/
│   └── shared/
│
├── scripts/                    # CLI & Setup Scripts
│   ├── init_db.py              # Database Init & Seeding Script
│   ├── seed_db.py              # Idempotent Seeder
│   └── create_admin.py         # Super Admin Account Creator
│
└── tests/                      # Pytest Test Suite
    ├── conftest.py
    ├── test_auth.py
    ├── test_users.py
    ├── test_customers.py
    ├── test_predictions.py
    └── test_cases.py
```

---

## 👥 Roles & Demo Credentials

All demo accounts share the password: `Demo@123`

| Role | Email | Employee ID | Tier | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Super Admin** | `admin@retainiq.demo` | `ADMIN-001` | N/A | System administration, user/role management, settings, audit trail |
| **Retention Manager** | `manager@retainiq.demo` | `MAN-001` | N/A | Risk queue oversight, case assignment, team analytics, playbooks |
| **Data Analyst** | `analyst@retainiq.demo` | `ANA-001` | N/A | Dataset validation, model training, ROC-AUC metrics, feature analysis |
| **Retention Agent (Tier A)** | `agent@retainiq.demo` | `AGT-001` | Tier A | High/Critical priority cases, contact log, offer delivery |
| **Retention Agent (Tier B)** | `agent2@retainiq.demo` | `AGT-002` | Tier B | Medium/High priority cases, customer follow-up calls |
| **Retention Agent (Tier C)** | `agent3@retainiq.demo` | `AGT-003` | Tier C | General/Low priority cases, onboarding check-ins |
| **Auditor / Compliance** | `auditor@retainiq.demo` | `AUD-001` | N/A | Read-only compliance review, audit logs, predictions inspection |

---

## ⚙️ Local Installation & Setup

### Step 1: Clone or Open Project
```bash
cd RetainIQ-AI
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment
- **Windows (Command Prompt / PowerShell)**:
  ```powershell
  venv\Scripts\activate
  ```
- **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables
Create `.env` file in the root directory:
```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=retainiq_super_secret_session_key_2026

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=retainiq_db

UPLOAD_FOLDER=uploads/datasets
MODEL_FOLDER=models

SESSION_COOKIE_SECURE=False
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
```

### Step 6: Initialize Database & Train Baseline Model
```bash
python scripts/init_db.py
```
This single command automatically:
1. Connects to your local MySQL instance.
2. Creates the database `retainiq_db`.
3. Creates all tables and indexes.
4. Seeds all roles, permissions, departments, system settings, and demo users.
5. Trains the initial machine learning pipeline on `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`.
6. Populates benchmark at-risk customers and initial retention cases.

### Step 7: Run the Application
```bash
python app.py
```

### Step 8: Open in Browser
- **Frontend Dashboard & Landing**: [http://127.0.0.1:5000](http://127.0.0.1:5000)
- **Login Portal**: [http://127.0.0.1:5000/login.html](http://127.0.0.1:5000/login.html)
- **Health Check**: [http://127.0.0.1:5000/health](http://127.0.0.1:5000/health)

---

## 🧪 Running Automated Tests

Run the full pytest suite:
```bash
pytest -v
```

Tests cover:
- **Authentication**: Successful login, bad password, lockout, role enforcement, session logout.
- **User Management**: User creation, duplicate email rejection, role/status updates.
- **Customer CRUD**: Customer addition, search, pagination, updates.
- **Machine Learning**: Direct model inference, persistent customer predictions, history records.
- **Case Lifecycle**: Case creation, smart agent assignment, interaction recording, follow-up scheduling, and case resolution.

---

## 📊 Key REST API Endpoints

### Authentication
- `POST /api/auth/login` — Session login
- `POST /api/auth/logout` — Session logout
- `GET /api/auth/me` — Current authenticated user profile

### Predictions & Machine Learning
- `POST /api/predictions/customer/<customer_id>` — Predict and store churn score for persistent customer
- `POST /api/predictions` — Direct prediction calculation
- `GET /api/risk-queue` — Sorted priority retention queue
- `POST /api/ml/train` — Train candidate models, evaluate metrics, and save best pipeline
- `GET /api/ml/models` — List trained model versions
- `PATCH /api/ml/models/<id>/activate` — Set active production model
- `GET /api/ml/features` — Global feature importance breakdown

### Retention Cases & Workflow
- `GET /api/cases` — Filterable retention cases
- `POST /api/cases` — Create new retention case
- `GET /api/cases/<id>` — Complete case details with timeline
- `POST /api/cases/<id>/assign` — Assign agent to case
- `POST /api/cases/<id>/auto-assign` — Smart auto-assignment by tier & workload
- `POST /api/cases/<id>/interactions` — Record customer call/email interaction
- `POST /api/cases/<id>/followups` — Schedule customer follow-up
- `PATCH /api/followups/<id>/complete` — Mark follow-up completed
- `PATCH /api/cases/<id>/close` — Mark outcome (`RETAINED` / `CHURNED`)

### Analytics & Reports
- `GET /api/dashboard/<admin|manager|analyst|agent|auditor>` — Real role KPI summaries
- `GET /api/analytics/churn-by-contract` — Chart.js series
- `GET /api/analytics/risk-distribution` — Risk donut chart series
- `GET /api/analytics/retention-funnel` — Funnel chart series
- `GET /api/reports/customer-risk` — Export Customer Risk CSV
- `GET /api/reports/retention-performance` — Export Retention Performance CSV

---

## 🔒 Security & Integrity

1. **No Plaintext Passwords**: All user passwords are encrypted using Werkzeug's secure PBKDF2/Scrypt hash algorithms.
2. **Server-side RBAC**: Authorization is enforced strictly on the Flask API endpoints; unauthorized requests return `403 Forbidden`.
3. **Prepared Statements**: All database operations utilize SQLAlchemy ORM parameterized queries to prevent SQL injection.
4. **Environment Isolation**: MySQL credentials and secrets are loaded from `.env` and excluded from source control.
