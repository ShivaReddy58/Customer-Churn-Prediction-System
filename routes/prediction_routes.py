from flask import Blueprint, request, jsonify, session
from services.prediction_service import run_prediction_for_customer, run_direct_prediction
from services.permission_service import login_required, permission_required
from models_db.prediction import Prediction
from models_db.customer import Customer
from sqlalchemy import desc, case

prediction_bp = Blueprint("predictions", __name__, url_prefix="/api")

@prediction_bp.route("/predictions/customer/<identifier>", methods=["POST"])
@login_required
@permission_required("RUN_PREDICTION")
def predict_customer_route(identifier):
    try:
        res = run_prediction_for_customer(identifier, user_id=session.get("user_id"))
        return jsonify({
            "success": True,
            "message": "Prediction executed successfully",
            "data": res
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except RuntimeError as re:
        return jsonify({"success": False, "message": str(re)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": f"Prediction failed: {str(e)}"}), 500

@prediction_bp.route("/predictions", methods=["POST"])
@login_required
def direct_prediction_route():
    data = request.get_json() or {}
    try:
        res = run_direct_prediction(data)
        return jsonify({
            "success": True,
            "message": "Direct prediction scored successfully",
            "data": res
        }), 200
    except RuntimeError as re:
        return jsonify({"success": False, "message": str(re)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": f"Prediction error: {str(e)}"}), 500

@prediction_bp.route("/risk-queue", methods=["GET"])
@login_required
def get_risk_queue():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    
    # Priority sorting order: CRITICAL -> HIGH -> MEDIUM -> LOW
    priority_order = case(
        (Prediction.priority_level == "CRITICAL", 1),
        (Prediction.priority_level == "HIGH", 2),
        (Prediction.priority_level == "MEDIUM", 3),
        (Prediction.priority_level == "LOW", 4),
        else_=5
    )
    
    # Get latest prediction per customer
    query = Prediction.query.order_by(
        priority_order,
        desc(Prediction.priority_score),
        desc(Prediction.churn_probability)
    )
    
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    
    items = []
    for p in paginated.items:
        c = Customer.query.get(p.customer_id)
        p_dict = p.to_dict()
        p_dict["customer"] = c.to_dict() if c else None
        items.append(p_dict)
        
    return jsonify({
        "success": True,
        "data": items,
        "pagination": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages
        }
    }), 200
