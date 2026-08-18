from datetime import datetime
from extensions import db

class Offer(db.Model):
    __tablename__ = "offers"

    id = db.Column(db.Integer, primary_key=True)
    offer_code = db.Column(db.String(50), nullable=False, unique=True)
    offer_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    offer_type = db.Column(db.String(50), nullable=False)
    discount_value = db.Column(db.Numeric(10, 2), default=0.00)
    status = db.Column(db.String(20), default="ACTIVE")
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "offer_code": self.offer_code,
            "offer_name": self.offer_name,
            "description": self.description,
            "offer_type": self.offer_type,
            "discount_value": float(self.discount_value) if self.discount_value is not None else 0.0,
            "status": self.status,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class CustomerOffer(db.Model):
    __tablename__ = "customer_offers"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("retention_cases.id", ondelete="CASCADE"), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    offer_id = db.Column(db.Integer, db.ForeignKey("offers.id"), nullable=False)
    offered_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    offered_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default="OFFERED")
    customer_response = db.Column(db.String(50))
    responded_at = db.Column(db.DateTime)

    offer = db.relationship("Offer")
    offered_by_user = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "case_id": self.case_id,
            "customer_id": self.customer_id,
            "offer_id": self.offer_id,
            "offer_name": self.offer.offer_name if self.offer else None,
            "offer_code": self.offer.offer_code if self.offer else None,
            "offered_by": self.offered_by,
            "offered_by_name": self.offered_by_user.full_name if self.offered_by_user else None,
            "offered_at": self.offered_at.isoformat() if self.offered_at else None,
            "status": self.status,
            "customer_response": self.customer_response,
            "responded_at": self.responded_at.isoformat() if self.responded_at else None
        }
