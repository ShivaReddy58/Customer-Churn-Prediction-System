from datetime import datetime
from extensions import db

class Interaction(db.Model):
    __tablename__ = "interactions"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("retention_cases.id", ondelete="CASCADE"), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    contact_method = db.Column(db.String(30), nullable=False)
    customer_response = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text)
    interaction_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    agent = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "case_id": self.case_id,
            "customer_id": self.customer_id,
            "agent_id": self.agent_id,
            "agent_name": self.agent.full_name if self.agent else None,
            "contact_method": self.contact_method,
            "customer_response": self.customer_response,
            "notes": self.notes,
            "interaction_at": self.interaction_at.isoformat() if self.interaction_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
