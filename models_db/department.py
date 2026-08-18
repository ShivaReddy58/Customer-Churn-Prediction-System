from datetime import datetime
from extensions import db

class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    department_code = db.Column(db.String(20), nullable=False, unique=True)
    department_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="ACTIVE")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    users = db.relationship("User", backref="department_rel", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "department_code": self.department_code,
            "department_name": self.department_name,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
