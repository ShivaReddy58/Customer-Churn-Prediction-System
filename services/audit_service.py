from flask import request, session
from extensions import db
from models_db.audit_log import AuditLog

def log_audit_event(action, module, entity_type=None, entity_id=None, old_value=None, new_value=None, user_id=None):
    """
    Creates an immutable audit log entry in the database.
    """
    try:
        current_uid = user_id or session.get("user_id")
        ip = request.remote_addr if request else "127.0.0.1"
        user_agent = request.headers.get("User-Agent", "Unknown") if request else "Internal"
        
        audit_entry = AuditLog(
            user_id=current_uid,
            action=action,
            module=module,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip,
            user_agent=user_agent[:255] if user_agent else None
        )
        db.session.add(audit_entry)
        db.session.commit()
        return audit_entry
    except Exception as e:
        db.session.rollback()
        # Non-blocking fallback so operational queries don't fail if audit log fails
        return None
