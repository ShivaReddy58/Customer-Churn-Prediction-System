from datetime import datetime
from extensions import db

class RetentionCase(db.Model):
    __tablename__ = "retention_cases"

    id = db.Column(db.Integer, primary_key=True)
    case_number = db.Column(db.String(50), nullable=False, unique=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    prediction_id = db.Column(db.Integer, db.ForeignKey("predictions.id", ondelete="SET NULL"))
    assigned_agent_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    assigned_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))

    priority_level = db.Column(db.String(20), default="MEDIUM")
    priority_score = db.Column(db.Integer, default=50)
    status = db.Column(db.String(30), default="NEW")

    opened_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_at = db.Column(db.DateTime)
    closed_at = db.Column(db.DateTime)

    resolution = db.Column(db.String(50))
    resolution_notes = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    assigned_agent = db.relationship("User", foreign_keys=[assigned_agent_id])
    assigner = db.relationship("User", foreign_keys=[assigned_by])
    prediction_rel = db.relationship("Prediction")

    interactions = db.relationship("Interaction", backref="retention_case", cascade="all, delete-orphan", order_by="desc(Interaction.created_at)")
    follow_ups = db.relationship("FollowUp", backref="retention_case", cascade="all, delete-orphan", order_by="asc(FollowUp.scheduled_at)")
    customer_offers = db.relationship("CustomerOffer", backref="retention_case", cascade="all, delete-orphan")
    assignments = db.relationship("CaseAssignment", backref="retention_case", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "case_number": self.case_number,
            "customer_id": self.customer_id,
            "customer_name": self.customer.full_name if self.customer else None,
            "customer_code": self.customer.customer_id if self.customer else None,
            "prediction_id": self.prediction_id,
            "assigned_agent_id": self.assigned_agent_id,
            "assigned_agent_name": self.assigned_agent.full_name if self.assigned_agent else None,
            "assigned_by": self.assigned_by,
            "priority_level": self.priority_level,
            "priority_score": self.priority_score,
            "status": self.status,
            "opened_at": self.opened_at.isoformat() if self.opened_at else None,
            "due_at": self.due_at.isoformat() if self.due_at else None,
            "closed_at": self.closed_at.isoformat() if self.closed_at else None,
            "resolution": self.resolution,
            "resolution_notes": self.resolution_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

class CaseAssignment(db.Model):
    __tablename__ = "case_assignments"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("retention_cases.id", ondelete="CASCADE"), nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    assignment_reason = db.Column(db.Text)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    unassigned_at = db.Column(db.DateTime)
    active = db.Column(db.Boolean, default=True)

    agent = db.relationship("User", foreign_keys=[agent_id])

    def to_dict(self):
        return {
            "id": self.id,
            "case_id": self.case_id,
            "agent_id": self.agent_id,
            "agent_name": self.agent.full_name if self.agent else None,
            "assigned_by": self.assigned_by,
            "assignment_reason": self.assignment_reason,
            "assigned_at": self.assigned_at.isoformat() if self.assigned_at else None,
            "unassigned_at": self.unassigned_at.isoformat() if self.unassigned_at else None,
            "active": self.active
        }
