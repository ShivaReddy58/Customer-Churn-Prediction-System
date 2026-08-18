from datetime import datetime
from extensions import db

class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    model_version_id = db.Column(db.Integer, db.ForeignKey("model_versions.id", ondelete="SET NULL"))
    churn_probability = db.Column(db.Numeric(5, 4), nullable=False)
    predicted_class = db.Column(db.String(20), nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)
    priority_score = db.Column(db.Integer, nullable=False)
    priority_level = db.Column(db.String(20), nullable=False)
    customer_value_score = db.Column(db.Integer, nullable=False)
    recommended_contact_window = db.Column(db.String(50))
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    predicted_at = db.Column(db.DateTime, default=datetime.utcnow)

    factors = db.relationship("PredictionFactor", backref="prediction", cascade="all, delete-orphan")

    def to_dict(self):
        prob = float(self.churn_probability) if self.churn_probability is not None else 0.0
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "model_version_id": self.model_version_id,
            "churn_probability": prob,
            "churn_percentage": round(prob * 100, 1),
            "predicted_class": self.predicted_class,
            "risk_level": self.risk_level,
            "priority_score": self.priority_score,
            "priority_level": self.priority_level,
            "customer_value_score": self.customer_value_score,
            "recommended_contact_window": self.recommended_contact_window,
            "created_by": self.created_by,
            "predicted_at": self.predicted_at.isoformat() if self.predicted_at else None,
            "factors": [f.to_dict() for f in self.factors]
        }

class PredictionFactor(db.Model):
    __tablename__ = "prediction_factors"

    id = db.Column(db.Integer, primary_key=True)
    prediction_id = db.Column(db.Integer, db.ForeignKey("predictions.id", ondelete="CASCADE"), nullable=False)
    factor_name = db.Column(db.String(100), nullable=False)
    factor_value = db.Column(db.String(100))
    influence_score = db.Column(db.Numeric(5, 2), default=0.0)
    influence_level = db.Column(db.String(20), default="MEDIUM")
    direction = db.Column(db.String(30), default="INCREASES_RISK")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "prediction_id": self.prediction_id,
            "factor_name": self.factor_name,
            "factor_value": self.factor_value,
            "influence_score": float(self.influence_score) if self.influence_score is not None else 0.0,
            "influence_level": self.influence_level,
            "direction": self.direction,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
