from datetime import datetime
from extensions import db

class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    action = db.Column(db.String(100), nullable=False)
    module = db.Column(db.String(50), nullable=False)
    entity_type = db.Column(db.String(50))
    entity_id = db.Column(db.Integer)
    old_value = db.Column(db.JSON)
    new_value = db.Column(db.JSON)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_rel = db.relationship("User")

    def to_dict(self):
        user_name = self.user_rel.full_name if self.user_rel else "System"
        ts = self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else ""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": user_name,
            "user": user_name,
            "user_email": self.user_rel.email if self.user_rel else None,
            "user_role": self.user_rel.role_rel.role_name if (self.user_rel and self.user_rel.role_rel) else None,
            "role": self.user_rel.role_rel.role_name if (self.user_rel and self.user_rel.role_rel) else "SYSTEM",
            "action": self.action,
            "module": self.module,
            "entity": f"{self.entity_type or ''} #{self.entity_id or ''}".strip(),
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "ip_address": self.ip_address,
            "ip": self.ip_address or "127.0.0.1",
            "user_agent": self.user_agent,
            "status": "Success",
            "timestamp": ts,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
