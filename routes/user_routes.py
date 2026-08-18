from flask import Blueprint, request, jsonify, session
from extensions import db
from models_db.user import User
from models_db.role import Role
from models_db.department import Department
from services.permission_service import login_required, permission_required, roles_required
from services.audit_service import log_audit_event

user_bp = Blueprint("users", __name__, url_prefix="/api/users")

@user_bp.route("", methods=["GET"])
@login_required
def list_users():
    role_filter = request.args.get("role")
    status_filter = request.args.get("status")
    search = request.args.get("search")
    tier_filter = request.args.get("priority_tier")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    
    query = User.query
    if role_filter:
        role = Role.query.filter_by(role_name=role_filter).first()
        if role:
            query = query.filter_by(role_id=role.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    if tier_filter:
        query = query.filter_by(priority_tier=tier_filter)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter((User.full_name.ilike(term)) | (User.email.ilike(term)) | (User.employee_id.ilike(term)))
        
    paginated = query.order_by(User.id.asc()).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        "success": True,
        "data": [u.to_dict() for u in paginated.items],
        "pagination": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages
        }
    }), 200

@user_bp.route("/<int:user_id>", methods=["GET"])
@login_required
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({
        "success": True,
        "data": user.to_dict()
    }), 200

@user_bp.route("", methods=["POST"])
@login_required
@permission_required("MANAGE_USERS")
def create_user():
    data = request.get_json() or {}
    emp_id = data.get("employee_id")
    email = data.get("email")
    full_name = data.get("full_name")
    password = data.get("password") or "Demo@123"
    role_name = data.get("role") or "RETENTION_AGENT"
    tier = data.get("priority_tier")
    dept_code = data.get("department") or "RETENTION"
    
    if not email or not full_name:
        return jsonify({"success": False, "message": "Email and Full Name are required."}), 400
        
    if User.query.filter_by(email=email.strip().lower()).first():
        return jsonify({"success": False, "message": "User with this email already exists."}), 409
        
    if not emp_id:
        count = User.query.count() + 1
        emp_id = f"USR-{100 + count}"
    elif User.query.filter_by(employee_id=emp_id).first():
        return jsonify({"success": False, "message": "User with this Employee ID already exists."}), 409
        
    role = Role.query.filter_by(role_name=role_name).first()
    if not role:
        role = Role.query.filter_by(role_name="RETENTION_AGENT").first()
        
    dept = Department.query.filter_by(department_code=dept_code).first()
    
    new_user = User(
        employee_id=emp_id,
        full_name=full_name,
        email=email.strip().lower(),
        role_id=role.id,
        department_id=dept.id if dept else None,
        priority_tier=tier,
        status=data.get("status", "ACTIVE")
    )
    new_user.set_password(password)
    
    db.session.add(new_user)
    db.session.commit()
    
    log_audit_event("USER_CREATED", "USERS", "User", new_user.id, None, new_user.to_dict())
    return jsonify({
        "success": True,
        "message": "User created successfully",
        "data": new_user.to_dict()
    }), 201

@user_bp.route("/<int:user_id>/status", methods=["PATCH"])
@login_required
@permission_required("MANAGE_USERS")
def update_user_status(user_id):
    data = request.get_json() or {}
    new_status = data.get("status")
    if new_status not in ("ACTIVE", "INACTIVE", "LOCKED"):
        return jsonify({"success": False, "message": "Invalid status value."}), 400
        
    user = User.query.get_or_404(user_id)
    old_val = user.to_dict()
    user.status = new_status
    if new_status == "ACTIVE":
        user.failed_login_attempts = 0
    db.session.commit()
    
    log_audit_event("USER_STATUS_UPDATED", "USERS", "User", user.id, old_val, user.to_dict())
    return jsonify({
        "success": True,
        "message": f"User status updated to {new_status}",
        "data": user.to_dict()
    }), 200

@user_bp.route("/<int:user_id>/role", methods=["PATCH"])
@login_required
@permission_required("MANAGE_ROLES")
def update_user_role(user_id):
    data = request.get_json() or {}
    new_role_name = data.get("role")
    role = Role.query.filter_by(role_name=new_role_name).first()
    if not role:
        return jsonify({"success": False, "message": "Invalid role."}), 400
        
    user = User.query.get_or_404(user_id)
    old_val = user.to_dict()
    user.role_id = role.id
    if "priority_tier" in data:
        user.priority_tier = data["priority_tier"]
    db.session.commit()
    
    log_audit_event("USER_ROLE_UPDATED", "USERS", "User", user.id, old_val, user.to_dict())
    return jsonify({
        "success": True,
        "message": f"User role updated to {new_role_name}",
        "data": user.to_dict()
    }), 200
