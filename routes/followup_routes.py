from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, session
from sqlalchemy import desc, asc
from extensions import db
from models_db.followup import FollowUp
from services.case_service import complete_case_followup
from services.permission_service import login_required, get_current_user

followup_bp = Blueprint("followups", __name__, url_prefix="/api/followups")

def filter_by_role(query, user):
    role_name = user.role_rel.role_name if user.role_rel else ""
    if role_name == "RETENTION_AGENT":
        return query.filter_by(assigned_user_id=user.id)
    return query

@followup_bp.route("/today", methods=["GET"])
@login_required
def get_today_followups():
    user = get_current_user()
    now = datetime.utcnow()
    start_today = datetime(now.year, now.month, now.day)
    end_today = start_today + timedelta(days=1)
    
    query = FollowUp.query.filter(
        FollowUp.status == "SCHEDULED",
        FollowUp.scheduled_at >= start_today,
        FollowUp.scheduled_at < end_today
    )
    query = filter_by_role(query, user)
    items = query.order_by(asc(FollowUp.scheduled_at)).all()
    
    return jsonify({
        "success": True,
        "data": [f.to_dict() for f in items]
    }), 200

@followup_bp.route("/upcoming", methods=["GET"])
@login_required
def get_upcoming_followups():
    user = get_current_user()
    now = datetime.utcnow()
    
    query = FollowUp.query.filter(
        FollowUp.status == "SCHEDULED",
        FollowUp.scheduled_at >= now
    )
    query = filter_by_role(query, user)
    items = query.order_by(asc(FollowUp.scheduled_at)).all()
    
    return jsonify({
        "success": True,
        "data": [f.to_dict() for f in items]
    }), 200

@followup_bp.route("/overdue", methods=["GET"])
@login_required
def get_overdue_followups():
    user = get_current_user()
    now = datetime.utcnow()
    
    query = FollowUp.query.filter(
        FollowUp.status == "SCHEDULED",
        FollowUp.scheduled_at < now
    )
    query = filter_by_role(query, user)
    items = query.order_by(asc(FollowUp.scheduled_at)).all()
    
    return jsonify({
        "success": True,
        "data": [f.to_dict() for f in items]
    }), 200

@followup_bp.route("/completed", methods=["GET"])
@login_required
def get_completed_followups():
    user = get_current_user()
    
    query = FollowUp.query.filter_by(status="COMPLETED")
    query = filter_by_role(query, user)
    items = query.order_by(desc(FollowUp.completed_at)).limit(50).all()
    
    return jsonify({
        "success": True,
        "data": [f.to_dict() for f in items]
    }), 200

@followup_bp.route("/<int:followup_id>/complete", methods=["PATCH"])
@login_required
def complete_followup_route(followup_id):
    data = request.get_json() or {}
    notes = data.get("notes")
    try:
        f = complete_case_followup(followup_id, session.get("user_id"), notes=notes)
        return jsonify({
            "success": True,
            "message": "Follow-up marked as completed",
            "data": f.to_dict()
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400
