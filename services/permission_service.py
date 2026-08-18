from functools import wraps
from flask import session, jsonify
from models_db.user import User
from models_db.role import Role
from models_db.permission import Permission, RolePermission

def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)

def user_has_permission(user, permission_key):
    if not user or not user.role_rel:
        return False
        
    # SUPER_ADMIN has full permissions
    if user.role_rel.role_name == "SUPER_ADMIN":
        return True
        
    perm = Permission.query.filter_by(permission_key=permission_key).first()
    if not perm:
        return False
        
    rp = RolePermission.query.filter_by(role_id=user.role_id, permission_id=perm.id).first()
    return rp is not None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"success": False, "message": "Authentication required. Please sign in."}), 401
        
        user = get_current_user()
        if not user or user.status != "ACTIVE":
            session.clear()
            return jsonify({"success": False, "message": "Account is inactive or session invalid."}), 401
            
        return f(*args, **kwargs)
    return decorated_function

def roles_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not session.get("user_id"):
                return jsonify({"success": False, "message": "Authentication required."}), 401
            
            user = get_current_user()
            if not user or user.status != "ACTIVE":
                session.clear()
                return jsonify({"success": False, "message": "Unauthorized."}), 401
                
            role_name = user.role_rel.role_name if user.role_rel else ""
            if role_name not in allowed_roles and role_name != "SUPER_ADMIN":
                return jsonify({"success": False, "message": "Forbidden. Insufficient role permissions."}), 403
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def permission_required(permission_key):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not session.get("user_id"):
                return jsonify({"success": False, "message": "Authentication required."}), 401
            
            user = get_current_user()
            if not user or user.status != "ACTIVE":
                session.clear()
                return jsonify({"success": False, "message": "Unauthorized."}), 401
                
            if not user_has_permission(user, permission_key):
                return jsonify({"success": False, "message": f"Forbidden. Missing required permission: {permission_key}"}), 403
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator
