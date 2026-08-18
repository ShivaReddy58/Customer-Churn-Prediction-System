from datetime import datetime
from extensions import db

class ModelVersion(db.Model):
    __tablename__ = "model_versions"

    id = db.Column(db.Integer, primary_key=True)
    version_name = db.Column(db.String(50), nullable=False, unique=True)
    algorithm = db.Column(db.String(100), nullable=False)
    model_path = db.Column(db.String(255), nullable=False)
    accuracy = db.Column(db.Numeric(5, 4), default=0.0)
    precision_score = db.Column(db.Numeric(5, 4), default=0.0)
    recall_score = db.Column(db.Numeric(5, 4), default=0.0)
    f1_score = db.Column(db.Numeric(5, 4), default=0.0)
    roc_auc = db.Column(db.Numeric(5, 4), default=0.0)
    training_rows = db.Column(db.Integer, default=0)
    training_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "version_name": self.version_name,
            "algorithm": self.algorithm,
            "model_path": self.model_path,
            "accuracy": float(self.accuracy) if self.accuracy is not None else 0.0,
            "precision_score": float(self.precision_score) if self.precision_score is not None else 0.0,
            "recall_score": float(self.recall_score) if self.recall_score is not None else 0.0,
            "f1_score": float(self.f1_score) if self.f1_score is not None else 0.0,
            "roc_auc": float(self.roc_auc) if self.roc_auc is not None else 0.0,
            "training_rows": self.training_rows,
            "training_date": self.training_date.isoformat() if self.training_date else None,
            "is_active": self.is_active,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
