from datetime import datetime
from extensions import db

class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(50), nullable=False, unique=True)
    role_level = db.Column(db.Integer, nullable=False, unique=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    users = db.relationship("User", backref="role_rel", lazy=True)
    role_permissions = db.relationship("RolePermission", backref="role", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "role_name": self.role_name,
            "role_level": self.role_level,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
