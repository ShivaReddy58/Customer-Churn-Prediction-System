from datetime import datetime
from extensions import db

class Customer(db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(50), nullable=False, unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(30))

    gender = db.Column(db.String(20), default="Male")
    senior_citizen = db.Column(db.Integer, default=0)
    partner = db.Column(db.String(10), default="No")
    dependents = db.Column(db.String(10), default="No")
    tenure = db.Column(db.Integer, default=0)

    phone_service = db.Column(db.String(10), default="Yes")
    multiple_lines = db.Column(db.String(30), default="No")

    internet_service = db.Column(db.String(30), default="DSL")
    online_security = db.Column(db.String(30), default="No")
    online_backup = db.Column(db.String(30), default="No")
    device_protection = db.Column(db.String(30), default="No")
    tech_support = db.Column(db.String(30), default="No")
    streaming_tv = db.Column(db.String(30), default="No")
    streaming_movies = db.Column(db.String(30), default="No")

    contract = db.Column(db.String(30), default="Month-to-month")
    paperless_billing = db.Column(db.String(10), default="Yes")
    payment_method = db.Column(db.String(50), default="Electronic check")

    monthly_charges = db.Column(db.Numeric(10, 2), default=0.00)
    total_charges = db.Column(db.Numeric(10, 2), default=0.00)

    complaints_last_90_days = db.Column(db.Integer, default=0)
    customer_value_score = db.Column(db.Integer, default=50)

    customer_status = db.Column(db.String(20), default="ACTIVE")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    predictions = db.relationship("Prediction", backref="customer", cascade="all, delete-orphan", order_by="desc(Prediction.predicted_at)")
    cases = db.relationship("RetentionCase", backref="customer", cascade="all, delete-orphan")

    def to_dict(self):
        latest_pred = self.predictions[0] if self.predictions else None
        latest_case = self.cases[0] if self.cases else None
        
        churn_prob = round(float(latest_pred.churn_probability) * 100, 1) if latest_pred else 25.0
        risk_lvl = latest_pred.risk_level if latest_pred else "LOW"
        p_lvl = latest_pred.priority_level if latest_pred else "LOW"
        p_score = latest_pred.priority_score if latest_pred else 30
        
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "name": self.full_name,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "gender": self.gender,
            "senior_citizen": self.senior_citizen,
            "partner": self.partner,
            "dependents": self.dependents,
            "tenure": self.tenure,
            "phone_service": self.phone_service,
            "multiple_lines": self.multiple_lines,
            "internet_service": self.internet_service,
            "online_security": self.online_security,
            "online_backup": self.online_backup,
            "device_protection": self.device_protection,
            "tech_support": self.tech_support,
            "streaming_tv": self.streaming_tv,
            "streaming_movies": self.streaming_movies,
            "contract": self.contract,
            "paperless_billing": self.paperless_billing,
            "payment_method": self.payment_method,
            "monthly_charges": float(self.monthly_charges) if self.monthly_charges is not None else 0.0,
            "total_charges": float(self.total_charges) if self.total_charges is not None else 0.0,
            "complaints_last_90_days": self.complaints_last_90_days,
            "customer_value_score": self.customer_value_score,
            "customer_status": self.customer_status,
            "status": self.customer_status,
            "churnProbability": churn_prob,
            "riskLevel": risk_lvl,
            "priorityLevel": p_lvl,
            "priorityScore": p_score,
            "assignedAgent": latest_case.assigned_agent.full_name if (latest_case and latest_case.assigned_agent) else "Unassigned",
            "caseStatus": latest_case.status if latest_case else "NONE",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "latest_prediction": latest_pred.to_dict() if latest_pred else None,
            "latest_case": latest_case.to_dict() if latest_case else None
        }
