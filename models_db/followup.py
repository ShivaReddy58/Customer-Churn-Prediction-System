from datetime import datetime
from extensions import db

class FollowUp(db.Model):
    __tablename__ = "follow_ups"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("retention_cases.id", ondelete="CASCADE"), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    assigned_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    reason = db.Column(db.String(255), nullable=False)
    scheduled_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(30), default="SCHEDULED")
    completed_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    assigned_user = db.relationship("User")
    customer = db.relationship("Customer")

    def to_dict(self):
        now = datetime.utcnow()
        computed_status = self.status
        if self.status == "SCHEDULED" and self.scheduled_at and self.scheduled_at < now:
            computed_status = "OVERDUE"

        return {
            "id": self.id,
            "case_id": self.case_id,
            "customer_id": self.customer_id,
            "customer_name": self.customer.full_name if self.customer else None,
            "assigned_user_id": self.assigned_user_id,
            "assigned_user_name": self.assigned_user.full_name if self.assigned_user else None,
            "reason": self.reason,
            "scheduled_at": self.scheduled_at.isoformat() if self.scheduled_at else None,
            "status": computed_status,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
