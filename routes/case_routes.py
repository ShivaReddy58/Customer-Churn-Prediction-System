from flask import Blueprint, request, jsonify, session
from sqlalchemy import desc, or_
from extensions import db
from models_db.retention_case import RetentionCase, CaseAssignment
from models_db.customer import Customer
from models_db.user import User
from models_db.interaction import Interaction
from models_db.followup import FollowUp
from models_db.offer import CustomerOffer
from services.case_service import (
    create_retention_case,
    assign_case_to_agent,
    auto_assign_case,
    add_case_interaction,
    schedule_case_followup,
    close_retention_case
)
from services.permission_service import login_required, permission_required, roles_required, get_current_user

case_bp = Blueprint("cases", __name__, url_prefix="/api")

@case_bp.route("/cases", methods=["GET"])
@login_required
def list_cases():
    status_filter = request.args.get("status")
    priority_filter = request.args.get("priority")
    agent_id = request.args.get("agent_id", type=int)
    search = request.args.get("search")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    
    query = RetentionCase.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if priority_filter:
        query = query.filter_by(priority_level=priority_filter)
    if agent_id:
        query = query.filter_by(assigned_agent_id=agent_id)
    if search:
        term = f"%{search.strip()}%"
        query = query.join(Customer, RetentionCase.customer_id == Customer.id).filter(
            or_(
                RetentionCase.case_number.ilike(term),
                Customer.customer_id.ilike(term),
                Customer.full_name.ilike(term)
            )
        )
        
    paginated = query.order_by(desc(RetentionCase.priority_score), desc(RetentionCase.opened_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        "success": True,
        "data": [c.to_dict() for c in paginated.items],
        "pagination": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages
        }
    }), 200

@case_bp.route("/cases/<int:case_id>", methods=["GET"])
@login_required
def get_case_details(case_id):
    case = RetentionCase.query.get_or_404(case_id)
    
    interactions = [i.to_dict() for i in case.interactions]
    followups = [f.to_dict() for f in case.follow_ups]
    offers = [o.to_dict() for o in case.customer_offers]
    assignments = [a.to_dict() for a in case.assignments]
    
    return jsonify({
        "success": True,
        "data": {
            "case": case.to_dict(),
            "customer": case.customer.to_dict() if case.customer else None,
            "prediction": case.prediction_rel.to_dict() if case.prediction_rel else None,
            "assigned_agent": case.assigned_agent.to_dict() if case.assigned_agent else None,
            "interactions": interactions,
            "followups": followups,
            "offers": offers,
            "assignment_history": assignments
        }
    }), 200

@case_bp.route("/cases", methods=["POST"])
@login_required
@permission_required("CREATE_CASE")
def create_case_route():
    data = request.get_json() or {}
    cust_id = data.get("customer_id")
    pred_id = data.get("prediction_id")
    
    if not cust_id:
        return jsonify({"success": False, "message": "Customer ID is required."}), 400
        
    try:
        case, is_new = create_retention_case(cust_id, pred_id, user_id=session.get("user_id"))
        return jsonify({
            "success": True,
            "message": "Retention case created successfully" if is_new else "Existing open case returned",
            "data": case.to_dict()
        }), 201 if is_new else 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400

@case_bp.route("/cases/<int:case_id>/assign", methods=["POST"])
@login_required
@permission_required("ASSIGN_CASE")
def assign_agent_route(case_id):
    data = request.get_json() or {}
    agent_id = data.get("agent_id")
    reason = data.get("reason", "Manual Manager Assignment")
    
    if not agent_id:
        return jsonify({"success": False, "message": "Agent ID is required."}), 400
        
    try:
        case = assign_case_to_agent(case_id, agent_id, session.get("user_id"), assignment_reason=reason)
        return jsonify({
            "success": True,
            "message": f"Case assigned to {case.assigned_agent.full_name}",
            "data": case.to_dict()
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@case_bp.route("/cases/<int:case_id>/auto-assign", methods=["POST"])
@login_required
@permission_required("ASSIGN_CASE")
def auto_assign_route(case_id):
    try:
        case = auto_assign_case(case_id, session.get("user_id"))
        return jsonify({
            "success": True,
            "message": f"Smart auto-assignment successful: {case.assigned_agent.full_name}",
            "data": case.to_dict()
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@case_bp.route("/agent/my-cases", methods=["GET"])
@login_required
def get_my_cases():
    user = get_current_user()
    if not user:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    status_filter = request.args.get("status")
    priority_filter = request.args.get("priority")
    
    query = RetentionCase.query.filter_by(assigned_agent_id=user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    else:
        query = query.filter(RetentionCase.status.notin_(["CLOSED", "RETAINED", "CHURNED"]))
        
    if priority_filter:
        query = query.filter_by(priority_level=priority_filter)
        
    cases = query.order_by(desc(RetentionCase.priority_score)).all()
    return jsonify({
        "success": True,
        "data": [c.to_dict() for c in cases]
    }), 200

@case_bp.route("/cases/<int:case_id>/interactions", methods=["POST"])
@login_required
@permission_required("UPDATE_CASE")
def add_interaction_route(case_id):
    data = request.get_json() or {}
    method = data.get("contact_method", "PHONE")
    response = data.get("customer_response", "FOLLOW_UP_REQUIRED")
    notes = data.get("notes", "")
    
    try:
        interaction = add_case_interaction(
            case_id, session.get("user_id"), method, response, notes
        )
        return jsonify({
            "success": True,
            "message": "Customer interaction logged successfully",
            "data": interaction.to_dict()
        }), 201
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400

@case_bp.route("/cases/<int:case_id>/followups", methods=["POST"])
@login_required
@permission_required("UPDATE_CASE")
def add_followup_route(case_id):
    data = request.get_json() or {}
    reason = data.get("reason", "Follow-up conversation")
    scheduled_at = data.get("scheduled_at")
    notes = data.get("notes")
    
    if not scheduled_at:
        return jsonify({"success": False, "message": "Scheduled date/time is required."}), 400
        
    try:
        followup = schedule_case_followup(
            case_id, None, session.get("user_id"), reason, scheduled_at, notes
        )
        return jsonify({
            "success": True,
            "message": "Follow-up scheduled successfully",
            "data": followup.to_dict()
        }), 201
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400

@case_bp.route("/cases/<int:case_id>/close", methods=["PATCH"])
@login_required
@permission_required("UPDATE_CASE")
def close_case_route(case_id):
    data = request.get_json() or {}
    resolution = data.get("resolution")
    notes = data.get("resolution_notes", "")
    
    if resolution not in ("RETAINED", "CHURNED", "ESCALATED", "CLOSED"):
        return jsonify({"success": False, "message": "Invalid case resolution outcome."}), 400
        
    try:
        case = close_retention_case(case_id, resolution, notes, session.get("user_id"))
        return jsonify({
            "success": True,
            "message": f"Case marked as {resolution}",
            "data": case.to_dict()
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400
