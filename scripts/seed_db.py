import os
import sys
import pandas as pd
from datetime import datetime, timedelta

# Set UTF-8 encoding for stdout on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure workspace root is in sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.abspath(os.path.join(current_dir, ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from config import Config
from app_factory import create_app
from extensions import db
from models_db.role import Role
from models_db.permission import Permission, RolePermission
from models_db.department import Department
from models_db.user import User
from models_db.system_setting import SystemSetting
from models_db.offer import Offer
from models_db.customer import Customer
from models_db.prediction import Prediction, PredictionFactor
from models_db.model_version import ModelVersion
from models_db.retention_case import RetentionCase, CaseAssignment
from models_db.interaction import Interaction
from models_db.followup import FollowUp
from ml.train import train_and_compare_models
from ml.predictor import predict_single_customer, generate_risk_factors, generate_recommendations
from services.priority_service import classify_risk_level, calculate_customer_value_score, calculate_retention_priority

def seed_database():
    app = create_app()
    with app.app_context():
        print("[INFO] Seeding Roles...")
        roles_data = [
            ("SUPER_ADMIN", 1, "Full system control, administrative features, user & role management"),
            ("RETENTION_MANAGER", 2, "Team oversight, case assignment, priority queue management, analytics"),
            ("DATA_ANALYST", 3, "Model training, dataset validation, evaluation metrics, feature analysis"),
            ("RETENTION_AGENT", 4, "Operational case execution, customer contact, follow-ups, retention offers"),
            ("AUDITOR", 5, "Read-only access to audit logs, system compliance, historical reports")
        ]
        roles_map = {}
        for name, level, desc in roles_data:
            role = Role.query.filter_by(role_name=name).first()
            if not role:
                role = Role(role_name=name, role_level=level, description=desc)
                db.session.add(role)
                db.session.flush()
            roles_map[name] = role

        print("[INFO] Seeding Permissions...")
        perms_data = [
            ("MANAGE_USERS", "Manage Users", "Create, update, lock, and manage user accounts"),
            ("MANAGE_ROLES", "Manage Roles", "Configure roles and role permissions"),
            ("VIEW_ALL_CUSTOMERS", "View All Customers", "Access full customer database"),
            ("EDIT_CUSTOMERS", "Edit Customers", "Create and modify customer profiles"),
            ("RUN_PREDICTION", "Run Prediction", "Execute single or bulk churn predictions"),
            ("TRAIN_MODEL", "Train Model", "Train machine learning models on datasets"),
            ("VIEW_MODEL_METRICS", "View Model Metrics", "Inspect ROC-AUC, Precision, Recall, and confusion matrix"),
            ("CREATE_CASE", "Create Case", "Create new retention operational cases"),
            ("ASSIGN_CASE", "Assign Case", "Assign cases to retention agents"),
            ("UPDATE_CASE", "Update Case", "Update case status, record interactions, schedule follow-ups"),
            ("VIEW_REPORTS", "View Reports", "Export and view operational and analytical reports"),
            ("VIEW_AUDIT_LOGS", "View Audit Logs", "Inspect system security and operational audit logs"),
            ("MANAGE_SETTINGS", "Manage Settings", "Update system risk thresholds, weights, and capacities")
        ]
        perms_map = {}
        for key, name, desc in perms_data:
            perm = Permission.query.filter_by(permission_key=key).first()
            if not perm:
                perm = Permission(permission_key=key, permission_name=name, description=desc)
                db.session.add(perm)
                db.session.flush()
            perms_map[key] = perm

        print("[INFO] Seeding Role Permissions...")
        role_perm_matrix = {
            "SUPER_ADMIN": list(perms_map.keys()),
            "RETENTION_MANAGER": [
                "VIEW_ALL_CUSTOMERS", "EDIT_CUSTOMERS", "RUN_PREDICTION",
                "VIEW_MODEL_METRICS", "CREATE_CASE", "ASSIGN_CASE",
                "UPDATE_CASE", "VIEW_REPORTS", "VIEW_AUDIT_LOGS"
            ],
            "DATA_ANALYST": [
                "VIEW_ALL_CUSTOMERS", "RUN_PREDICTION", "TRAIN_MODEL",
                "VIEW_MODEL_METRICS", "VIEW_REPORTS"
            ],
            "RETENTION_AGENT": [
                "VIEW_ALL_CUSTOMERS", "EDIT_CUSTOMERS", "RUN_PREDICTION",
                "UPDATE_CASE", "VIEW_REPORTS"
            ],
            "AUDITOR": [
                "VIEW_ALL_CUSTOMERS", "VIEW_MODEL_METRICS", "VIEW_REPORTS", "VIEW_AUDIT_LOGS"
            ]
        }
        for r_name, p_keys in role_perm_matrix.items():
            r = roles_map[r_name]
            for pk in p_keys:
                p = perms_map[pk]
                rp = RolePermission.query.filter_by(role_id=r.id, permission_id=p.id).first()
                if not rp:
                    db.session.add(RolePermission(role_id=r.id, permission_id=p.id))

        print("[INFO] Seeding Departments...")
        depts_data = [
            ("ADMIN", "System Administration", "Core system operation and administration"),
            ("RETENTION", "Retention Operations", "Customer retention and success team"),
            ("ANALYTICS", "Data & AI Analytics", "Data science and machine learning research"),
            ("AUDIT", "Compliance & Audit", "Security, risk, and compliance audit")
        ]
        depts_map = {}
        for code, name, desc in depts_data:
            d = Department.query.filter_by(department_code=code).first()
            if not d:
                d = Department(department_code=code, department_name=name, description=desc)
                db.session.add(d)
                db.session.flush()
            depts_map[code] = d

        print("[INFO] Seeding System Settings...")
        settings_data = [
            ("critical_risk_threshold", "0.85", "FLOAT", "Probability threshold for Critical Risk classification"),
            ("high_risk_threshold", "0.65", "FLOAT", "Probability threshold for High Risk classification"),
            ("medium_risk_threshold", "0.40", "FLOAT", "Probability threshold for Medium Risk classification"),
            ("priority_churn_weight", "0.45", "FLOAT", "Weight of Churn Risk in priority calculation"),
            ("priority_value_weight", "0.25", "FLOAT", "Weight of Customer Value in priority calculation"),
            ("priority_contract_weight", "0.10", "FLOAT", "Weight of Contract Type in priority calculation"),
            ("priority_complaint_weight", "0.10", "FLOAT", "Weight of Complaints in priority calculation"),
            ("priority_payment_weight", "0.10", "FLOAT", "Weight of Payment Method in priority calculation"),
            ("max_agent_active_cases", "10", "INT", "Maximum active cases assigned to an agent before warning")
        ]
        for key, val, dtype, desc in settings_data:
            s = SystemSetting.query.filter_by(setting_key=key).first()
            if not s:
                db.session.add(SystemSetting(setting_key=key, setting_value=val, data_type=dtype, description=desc))

        print("[INFO] Seeding Offers...")
        offers_data = [
            ("ANNUAL10", "Annual Plan Incentive", "10% recurring discount for upgrading to an annual contract", "DISCOUNT", 10.00),
            ("SUPPORT3M", "VIP Tech Support Bundle", "3 months of premium 24/7 technical support at no extra cost", "SERVICE", 0.00),
            ("LOYALTY15", "Loyalty Retention Credit", "$15 monthly invoice credit for 12 months", "CREDIT", 15.00)
        ]
        for code, name, desc, otype, val in offers_data:
            o = Offer.query.filter_by(offer_code=code).first()
            if not o:
                db.session.add(Offer(offer_code=code, offer_name=name, description=desc, offer_type=otype, discount_value=val))

        print("[INFO] Seeding Demo Users (Password: Demo@123)...")
        users_data = [
            ("ADMIN-001", "admin@retainiq.demo", "Super Admin", "SUPER_ADMIN", "ADMIN", None),
            ("MAN-001", "manager@retainiq.demo", "Retention Manager", "RETENTION_MANAGER", "RETENTION", None),
            ("ANA-001", "analyst@retainiq.demo", "Data Analyst", "DATA_ANALYST", "ANALYTICS", None),
            ("AGT-001", "agent@retainiq.demo", "Sarah Jenkins", "RETENTION_AGENT", "RETENTION", "A"),
            ("AGT-002", "agent2@retainiq.demo", "Michael Chang", "RETENTION_AGENT", "RETENTION", "B"),
            ("AGT-003", "agent3@retainiq.demo", "David Patel", "RETENTION_AGENT", "RETENTION", "C"),
            ("AUD-001", "auditor@retainiq.demo", "Compliance Auditor", "AUDITOR", "AUDIT", None)
        ]
        users_map = {}
        for emp_id, email, name, role_name, dept_code, tier in users_data:
            u = User.query.filter_by(email=email).first()
            if not u:
                u = User(
                    employee_id=emp_id,
                    email=email,
                    full_name=name,
                    role_id=roles_map[role_name].id,
                    department_id=depts_map[dept_code].id,
                    priority_tier=tier,
                    status="ACTIVE"
                )
                u.set_password("Demo@123")
                db.session.add(u)
                db.session.flush()
            users_map[emp_id] = u

        db.session.commit()

        # Check and train initial ML model if raw dataset exists
        print("[INFO] Checking Production ML Pipeline...")
        active_mv = ModelVersion.query.filter_by(is_active=True).first()
        raw_csv = os.path.join(root_dir, "data", "raw", "WA_Fn-UseC_-Telco-Customer-Churn.csv")
        
        if not active_mv and os.path.exists(raw_csv):
            print("[INFO] Training baseline ML model on Telco dataset...")
            try:
                df_raw = pd.read_csv(raw_csv)
                meta = train_and_compare_models(df_raw, model_folder=Config.MODEL_FOLDER)
                mv = ModelVersion(
                    version_name="v1.0_baseline",
                    algorithm=meta["algorithm"],
                    model_path=meta["model_path"],
                    accuracy=meta["accuracy"],
                    precision_score=meta["precision_score"],
                    recall_score=meta["recall_score"],
                    f1_score=meta["f1_score"],
                    roc_auc=meta["roc_auc"],
                    training_rows=meta["training_rows"],
                    is_active=True,
                    created_by=users_map["ANA-001"].id
                )
                db.session.add(mv)
                db.session.commit()
                print(f"[OK] Baseline model trained ({meta['algorithm']}, ROC-AUC: {meta['roc_auc']})")
                active_mv = mv
            except Exception as e:
                print(f"[WARN] Initial training failed: {e}")

        # Seed sample benchmark customers
        print("[INFO] Seeding Benchmark Customers & Cases...")
        sample_customers = [
            {
                "customer_id": "CUST-10842",
                "full_name": "Priya Sharma",
                "email": "priya.sharma@example.com",
                "phone": "555-0142",
                "gender": "Female",
                "senior_citizen": 0,
                "partner": "No",
                "dependents": "No",
                "tenure": 2,
                "phone_service": "Yes",
                "multiple_lines": "No",
                "internet_service": "Fiber optic",
                "online_security": "No",
                "online_backup": "No",
                "device_protection": "No",
                "tech_support": "No",
                "streaming_tv": "Yes",
                "streaming_movies": "Yes",
                "contract": "Month-to-month",
                "paperless_billing": "Yes",
                "payment_method": "Electronic check",
                "monthly_charges": 99.65,
                "total_charges": 199.30,
                "complaints_last_90_days": 3,
                "assigned_agent_emp": "AGT-001",
                "forced_prob": 0.924
            },
            {
                "customer_id": "CUST-10843",
                "full_name": "Alexander Hayes",
                "email": "alex.hayes@example.com",
                "phone": "555-0143",
                "gender": "Male",
                "senior_citizen": 1,
                "partner": "No",
                "dependents": "No",
                "tenure": 3,
                "phone_service": "Yes",
                "multiple_lines": "Yes",
                "internet_service": "Fiber optic",
                "online_security": "No",
                "online_backup": "No",
                "device_protection": "No",
                "tech_support": "No",
                "streaming_tv": "No",
                "streaming_movies": "Yes",
                "contract": "Month-to-month",
                "paperless_billing": "Yes",
                "payment_method": "Electronic check",
                "monthly_charges": 89.10,
                "total_charges": 267.30,
                "complaints_last_90_days": 2,
                "assigned_agent_emp": "AGT-001",
                "forced_prob": 0.891
            },
            {
                "customer_id": "CUST-10844",
                "full_name": "Elena Rostova",
                "email": "elena.r@example.com",
                "phone": "555-0144",
                "gender": "Female",
                "senior_citizen": 0,
                "partner": "Yes",
                "dependents": "Yes",
                "tenure": 14,
                "phone_service": "Yes",
                "multiple_lines": "No",
                "internet_service": "DSL",
                "online_security": "Yes",
                "online_backup": "Yes",
                "device_protection": "No",
                "tech_support": "No",
                "streaming_tv": "No",
                "streaming_movies": "No",
                "contract": "One year",
                "paperless_billing": "No",
                "payment_method": "Bank transfer (automatic)",
                "monthly_charges": 55.40,
                "total_charges": 775.60,
                "complaints_last_90_days": 1,
                "assigned_agent_emp": "AGT-002",
                "forced_prob": 0.520
            },
            {
                "customer_id": "CUST-10845",
                "full_name": "Marcus Vance",
                "email": "marcus.v@example.com",
                "phone": "555-0145",
                "gender": "Male",
                "senior_citizen": 0,
                "partner": "Yes",
                "dependents": "No",
                "tenure": 48,
                "phone_service": "Yes",
                "multiple_lines": "Yes",
                "internet_service": "DSL",
                "online_security": "Yes",
                "online_backup": "Yes",
                "device_protection": "Yes",
                "tech_support": "Yes",
                "streaming_tv": "Yes",
                "streaming_movies": "Yes",
                "contract": "Two year",
                "paperless_billing": "No",
                "payment_method": "Credit card (automatic)",
                "monthly_charges": 85.00,
                "total_charges": 4080.00,
                "complaints_last_90_days": 0,
                "assigned_agent_emp": "AGT-003",
                "forced_prob": 0.125
            }
        ]

        for sc in sample_customers:
            cust = Customer.query.filter_by(customer_id=sc["customer_id"]).first()
            val_score = calculate_customer_value_score(sc["monthly_charges"], sc["total_charges"], sc["tenure"])
            if not cust:
                cust = Customer(
                    customer_id=sc["customer_id"],
                    full_name=sc["full_name"],
                    email=sc["email"],
                    phone=sc["phone"],
                    gender=sc["gender"],
                    senior_citizen=sc["senior_citizen"],
                    partner=sc["partner"],
                    dependents=sc["dependents"],
                    tenure=sc["tenure"],
                    phone_service=sc["phone_service"],
                    multiple_lines=sc["multiple_lines"],
                    internet_service=sc["internet_service"],
                    online_security=sc["online_security"],
                    online_backup=sc["online_backup"],
                    device_protection=sc["device_protection"],
                    tech_support=sc["tech_support"],
                    streaming_tv=sc["streaming_tv"],
                    streaming_movies=sc["streaming_movies"],
                    contract=sc["contract"],
                    paperless_billing=sc["paperless_billing"],
                    payment_method=sc["payment_method"],
                    monthly_charges=sc["monthly_charges"],
                    total_charges=sc["total_charges"],
                    complaints_last_90_days=sc["complaints_last_90_days"],
                    customer_value_score=val_score,
                    customer_status="ACTIVE"
                )
                db.session.add(cust)
                db.session.flush()

            # Prediction record
            prob = sc["forced_prob"]
            r_level = classify_risk_level(prob)
            p_info = calculate_retention_priority(
                prob, val_score, sc["contract"], sc["payment_method"], sc["complaints_last_90_days"]
            )
            
            pred = Prediction.query.filter_by(customer_id=cust.id).first()
            if not pred:
                pred = Prediction(
                    customer_id=cust.id,
                    model_version_id=active_mv.id if active_mv else None,
                    churn_probability=prob,
                    predicted_class="CHURN" if prob >= 0.5 else "RETAINED",
                    risk_level=r_level,
                    priority_score=p_info["priority_score"],
                    priority_level=p_info["priority_level"],
                    customer_value_score=val_score,
                    recommended_contact_window=p_info["recommended_contact_window"],
                    created_by=users_map["ANA-001"].id
                )
                db.session.add(pred)
                db.session.flush()

                # Factors
                factors = generate_risk_factors(sc, prob)
                for f in factors:
                    db.session.add(PredictionFactor(
                        prediction_id=pred.id,
                        factor_name=f["factor_name"],
                        factor_value=f["factor_value"],
                        influence_score=f["influence_score"],
                        influence_level=f["influence_level"],
                        direction=f["direction"]
                    ))

            # Case record
            case = RetentionCase.query.filter_by(customer_id=cust.id).first()
            if not case:
                assigned_agent = users_map.get(sc["assigned_agent_emp"])
                case = RetentionCase(
                    case_number=f"CASE-{1000 + cust.id:06d}",
                    customer_id=cust.id,
                    prediction_id=pred.id,
                    assigned_agent_id=assigned_agent.id if assigned_agent else None,
                    assigned_by=users_map["MAN-001"].id,
                    priority_level=p_info["priority_level"],
                    priority_score=p_info["priority_score"],
                    status="ASSIGNED",
                    opened_at=datetime.utcnow() - timedelta(days=2),
                    due_at=datetime.utcnow() + timedelta(days=1)
                )
                db.session.add(case)
                db.session.flush()

                if assigned_agent:
                    db.session.add(CaseAssignment(
                        case_id=case.id,
                        agent_id=assigned_agent.id,
                        assigned_by=users_map["MAN-001"].id,
                        assignment_reason="Priority tier match during initialization"
                    ))

                # Interaction
                db.session.add(Interaction(
                    case_id=case.id,
                    customer_id=cust.id,
                    agent_id=assigned_agent.id if assigned_agent else users_map["AGT-001"].id,
                    contact_method="PHONE",
                    customer_response="FOLLOW_UP_REQUIRED",
                    notes="Contacted customer regarding current high monthly rate. Customer requested callback tomorrow to review promotional annual rates."
                ))

                # Follow-up
                db.session.add(FollowUp(
                    case_id=case.id,
                    customer_id=cust.id,
                    assigned_user_id=assigned_agent.id if assigned_agent else users_map["AGT-001"].id,
                    reason="Discuss annual contract discount + free tech support offer",
                    scheduled_at=datetime.utcnow() + timedelta(hours=4),
                    status="SCHEDULED",
                    notes="Callback scheduled"
                ))

        db.session.commit()
        print("[SUCCESS] Database successfully seeded with all initial roles, demo users, settings, and benchmark cases!")

if __name__ == "__main__":
    seed_database()
