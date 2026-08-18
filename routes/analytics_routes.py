from flask import Blueprint, jsonify, session
from services.analytics_service import (
    get_admin_dashboard_metrics,
    get_manager_dashboard_metrics,
    get_analyst_dashboard_metrics,
    get_agent_dashboard_metrics,
    get_chart_analytics
)
from services.permission_service import login_required, get_current_user
from models_db.audit_log import AuditLog
from models_db.prediction import Prediction
from models_db.customer import Customer
from sqlalchemy import desc

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api")

@analytics_bp.route("/dashboard/admin", methods=["GET"])
@login_required
def admin_dashboard():
    return jsonify({
        "success": True,
        "data": get_admin_dashboard_metrics()
    }), 200

@analytics_bp.route("/dashboard/manager", methods=["GET"])
@login_required
def manager_dashboard():
    return jsonify({
        "success": True,
        "data": get_manager_dashboard_metrics()
    }), 200

@analytics_bp.route("/dashboard/analyst", methods=["GET"])
@login_required
def analyst_dashboard():
    return jsonify({
        "success": True,
        "data": get_analyst_dashboard_metrics()
    }), 200

@analytics_bp.route("/dashboard/agent", methods=["GET"])
@login_required
def agent_dashboard():
    user = get_current_user()
    return jsonify({
        "success": True,
        "data": get_agent_dashboard_metrics(user.id)
    }), 200

@analytics_bp.route("/dashboard/auditor", methods=["GET"])
@login_required
def auditor_dashboard():
    total_logs = AuditLog.query.count()
    recent_logs = AuditLog.query.order_by(desc(AuditLog.created_at)).limit(20).all()
    predictions_count = Prediction.query.count()
    customers_count = Customer.query.count()
    
    return jsonify({
        "success": True,
        "data": {
            "total_logs": total_logs,
            "predictions_count": predictions_count,
            "customers_count": customers_count,
            "recent_activity": [l.to_dict() for l in recent_logs]
        }
    }), 200

@analytics_bp.route("/analytics/churn-by-contract", methods=["GET"])
@login_required
def churn_by_contract():
    charts = get_chart_analytics()
    return jsonify({
        "success": True,
        "data": charts["contract_chart"]
    }), 200

@analytics_bp.route("/analytics/risk-distribution", methods=["GET"])
@login_required
def risk_distribution():
    charts = get_chart_analytics()
    return jsonify({
        "success": True,
        "data": charts["risk_chart"]
    }), 200

@analytics_bp.route("/analytics/retention-funnel", methods=["GET"])
@login_required
def retention_funnel():
    charts = get_chart_analytics()
    return jsonify({
        "success": True,
        "data": charts["funnel_chart"]
    }), 200

@analytics_bp.route("/analytics/agent-performance", methods=["GET"])
@login_required
def agent_performance():
    charts = get_chart_analytics()
    return jsonify({
        "success": True,
        "data": charts["agent_performance"]
    }), 200

@analytics_bp.route("/analytics/all", methods=["GET"])
@login_required
def all_analytics():
    return jsonify({
        "success": True,
        "data": get_chart_analytics()
    }), 200
