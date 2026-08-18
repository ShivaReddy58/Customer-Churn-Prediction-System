from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), nullable=False, unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    priority_tier = db.Column(db.String(10), default=None)
    status = db.Column(db.String(20), default="ACTIVE")
    failed_login_attempts = db.Column(db.Integer, default=0)
    last_login = db.Column(db.DateTime, default=None)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        initials = "".join([part[0] for part in self.full_name.split() if part]).upper() if self.full_name else "U"
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "full_name": self.full_name,
            "name": self.full_name,
            "avatar": initials,
            "email": self.email,
            "role": self.role_rel.role_name if self.role_rel else None,
            "role_id": self.role_id,
            "role_level": self.role_rel.role_level if self.role_rel else None,
            "department": self.department_rel.department_name if self.department_rel else None,
            "department_id": self.department_id,
            "priority_tier": self.priority_tier,
            "status": self.status,
            "failed_login_attempts": self.failed_login_attempts,
            "last_login": self.last_login.strftime("%Y-%m-%d %H:%M") if self.last_login else "Never",
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
