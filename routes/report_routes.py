from flask import Blueprint, Response, request, jsonify
from services.report_service import generate_customer_risk_csv, generate_retention_performance_csv
from services.permission_service import login_required, permission_required

report_bp = Blueprint("reports", __name__, url_prefix="/api/reports")

@report_bp.route("/customer-risk", methods=["GET"])
@login_required
@permission_required("VIEW_REPORTS")
def export_customer_risk():
    risk = request.args.get("risk")
    csv_data = generate_customer_risk_csv(risk_filter=risk)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=customer_risk_report.csv"}
    )

@report_bp.route("/retention-performance", methods=["GET"])
@login_required
@permission_required("VIEW_REPORTS")
def export_retention_performance():
    csv_data = generate_retention_performance_csv()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=retention_performance_report.csv"}
    )
