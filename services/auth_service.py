from datetime import datetime
from flask import session
from extensions import db
from models_db.user import User
from services.audit_service import log_audit_event

def authenticate_user(email, password):
    """
    Validates user credentials against database hashed password.
    Tracks failed attempts and locks after 5 failed attempts.
    """
    if not email or not password:
        return False, "Email and password are required.", None
        
    user = User.query.filter_by(email=email.strip().lower()).first()
    if not user:
        return False, "Invalid email or password.", None
        
    if user.status == "LOCKED":
        return False, "Account is locked due to too many failed login attempts. Please contact an administrator.", None
        
    if user.status != "ACTIVE":
        return False, "Account is inactive. Please contact your administrator.", None
        
    if not user.check_password(password):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        if user.failed_login_attempts >= 5:
            user.status = "LOCKED"
            log_audit_event("USER_LOCKED", "AUTH", "User", user.id, None, {"reason": "5 failed login attempts"}, user_id=user.id)
        db.session.commit()
        return False, "Invalid email or password.", None
        
    # Login success
    user.failed_login_attempts = 0
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # Set Flask session
    session.clear()
    session["user_id"] = user.id
    session["user_email"] = user.email
    session["user_role"] = user.role_rel.role_name if user.role_rel else ""
    session.permanent = True
    
    log_audit_event("LOGIN", "AUTH", "User", user.id, None, {"email": user.email}, user_id=user.id)
    return True, "Login successful", user

def logout_user():
    uid = session.get("user_id")
    if uid:
        log_audit_event("LOGOUT", "AUTH", "User", uid, None, None, user_id=uid)
    session.clear()
    return True, "Logout successful"
