from datetime import datetime
from extensions import db

class SystemSetting(db.Model):
    __tablename__ = "system_settings"

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), nullable=False, unique=True)
    setting_value = db.Column(db.String(255), nullable=False)
    data_type = db.Column(db.String(30), default="STRING")
    description = db.Column(db.Text)
    updated_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    updater = db.relationship("User")

    def get_typed_value(self):
        if self.data_type == "FLOAT":
            try:
                return float(self.setting_value)
            except (ValueError, TypeError):
                return 0.0
        elif self.data_type == "INT":
            try:
                return int(self.setting_value)
            except (ValueError, TypeError):
                return 0
        elif self.data_type == "BOOLEAN":
            return str(self.setting_value).lower() in ("true", "1", "yes")
        return self.setting_value

    def to_dict(self):
        return {
            "id": self.id,
            "setting_key": self.setting_key,
            "setting_value": self.setting_value,
            "typed_value": self.get_typed_value(),
            "data_type": self.data_type,
            "description": self.description,
            "updated_by": self.updated_by,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
