from flask import Blueprint, request, jsonify, session
from services.auth_service import authenticate_user, logout_user
from services.permission_service import get_current_user, login_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    
    success, message, user = authenticate_user(email, password)
    if not success:
        return jsonify({
            "success": False,
            "message": message
        }), 401
        
    return jsonify({
        "success": True,
        "message": "Login successful",
        "user": {
            "id": user.id,
            "employee_id": user.employee_id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role_rel.role_name if user.role_rel else None,
            "role_level": user.role_rel.role_level if user.role_rel else None,
            "priority_tier": user.priority_tier
        }
    }), 200

@auth_bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    return jsonify({
        "success": True,
        "message": "Logged out successfully"
    }), 200

@auth_bp.route("/me", methods=["GET"])
def get_me():
    user = get_current_user()
    if not user or user.status != "ACTIVE":
        return jsonify({
            "success": False,
            "message": "Not authenticated"
        }), 401
        
    return jsonify({
        "success": True,
        "user": {
            "id": user.id,
            "employee_id": user.employee_id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role_rel.role_name if user.role_rel else None,
            "role_level": user.role_rel.role_level if user.role_rel else None,
            "department": user.department_rel.department_name if user.department_rel else None,
            "priority_tier": user.priority_tier
        }
    }), 200
