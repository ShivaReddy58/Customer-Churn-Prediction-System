from flask import Blueprint, request, jsonify, session
from sqlalchemy import desc
from extensions import db
from models_db.audit_log import AuditLog
from models_db.system_setting import SystemSetting
from models_db.role import Role
from models_db.permission import Permission, RolePermission
from models_db.department import Department
from services.permission_service import login_required, permission_required, roles_required
from services.audit_service import log_audit_event

admin_bp = Blueprint("admin", __name__, url_prefix="/api")

@admin_bp.route("/audit-logs", methods=["GET"])
@login_required
@permission_required("VIEW_AUDIT_LOGS")
def list_audit_logs():
    action = request.args.get("action")
    module = request.args.get("module")
    user_id = request.args.get("user_id", type=int)
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    
    query = AuditLog.query
    if action:
        query = query.filter_by(action=action)
    if module:
        query = query.filter_by(module=module)
    if user_id:
        query = query.filter_by(user_id=user_id)
        
    paginated = query.order_by(desc(AuditLog.created_at)).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        "success": True,
        "data": [l.to_dict() for l in paginated.items],
        "pagination": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages
        }
    }), 200

@admin_bp.route("/settings", methods=["GET"])
@login_required
@permission_required("MANAGE_SETTINGS")
def get_settings():
    settings = SystemSetting.query.all()
    return jsonify({
        "success": True,
        "data": {s.setting_key: s.get_typed_value() for s in settings}
    }), 200

@admin_bp.route("/settings", methods=["PUT"])
@login_required
@permission_required("MANAGE_SETTINGS")
def update_settings():
    data = request.get_json() or {}
    
    # Validate weights if present
    weight_keys = [
        "priority_churn_weight", "priority_value_weight",
        "priority_contract_weight", "priority_complaint_weight",
        "priority_payment_weight"
    ]
    if any(k in data for k in weight_keys):
        total_w = sum(float(data.get(k, 0)) for k in weight_keys if k in data)
        # Check if total is roughly 1.0 (or 100%)
        if total_w > 1.05 or total_w < 0.95:
            # Check if user sent percentages e.g. 45, 25, 10
            if total_w >= 95 and total_w <= 105:
                # normalize to fractions
                for k in weight_keys:
                    if k in data:
                        data[k] = str(float(data[k]) / 100.0)
            else:
                return jsonify({
                    "success": False,
                    "message": f"Priority component weights must sum to 100% (currently sums to {total_w * 100:.1f}%)."
                }), 400
                
    # Update settings
    for key, val in data.items():
        s = SystemSetting.query.filter_by(setting_key=key).first()
        if s:
            s.setting_value = str(val)
            s.updated_by = session.get("user_id")
            
    db.session.commit()
    log_audit_event("SETTING_CHANGED", "SYSTEM_SETTINGS", "SystemSetting", None, None, data)
    
    return jsonify({
        "success": True,
        "message": "System settings updated successfully"
    }), 200

@admin_bp.route("/roles", methods=["GET"])
@login_required
def list_roles():
    roles = Role.query.all()
    return jsonify({
        "success": True,
        "data": [r.to_dict() for r in roles]
    }), 200

@admin_bp.route("/departments", methods=["GET"])
@login_required
def list_departments():
    depts = Department.query.all()
    return jsonify({
        "success": True,
        "data": [d.to_dict() for d in depts]
    }), 200
