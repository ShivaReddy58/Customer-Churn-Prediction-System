from flask import Blueprint, request, jsonify, session
from services.customer_service import (
    get_customers_paginated,
    get_customer_by_code_or_id,
    create_customer,
    update_customer
)
from services.permission_service import login_required, permission_required
from models_db.prediction import Prediction

customer_bp = Blueprint("customers", __name__, url_prefix="/api/customers")

@customer_bp.route("", methods=["GET"])
@login_required
def get_customers():
    search = request.args.get("search")
    risk_level = request.args.get("risk_level")
    priority_level = request.args.get("priority_level")
    customer_status = request.args.get("customer_status")
    contract = request.args.get("contract")
    sort_by = request.args.get("sort_by", "newest")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    
    result = get_customers_paginated(
        search=search,
        risk_level=risk_level,
        priority_level=priority_level,
        customer_status=customer_status,
        contract=contract,
        sort_by=sort_by,
        page=page,
        per_page=per_page
    )
    return jsonify({
        "success": True,
        "data": result["items"],
        "pagination": result["pagination"]
    }), 200

@customer_bp.route("/<identifier>", methods=["GET"])
@login_required
def get_customer_details(identifier):
    customer = get_customer_by_code_or_id(identifier)
    if not customer:
        return jsonify({"success": False, "message": "Customer not found."}), 404
        
    return jsonify({
        "success": True,
        "data": customer.to_dict()
    }), 200

@customer_bp.route("", methods=["POST"])
@login_required
@permission_required("EDIT_CUSTOMERS")
def add_customer():
    data = request.get_json() or {}
    try:
        cust = create_customer(data, user_id=session.get("user_id"))
        return jsonify({
            "success": True,
            "message": "Customer created successfully",
            "data": cust.to_dict()
        }), 201
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 409
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400

@customer_bp.route("/<identifier>", methods=["PUT"])
@login_required
@permission_required("EDIT_CUSTOMERS")
def edit_customer(identifier):
    data = request.get_json() or {}
    cust = update_customer(identifier, data, user_id=session.get("user_id"))
    if not cust:
        return jsonify({"success": False, "message": "Customer not found."}), 404
        
    return jsonify({
        "success": True,
        "message": "Customer updated successfully",
        "data": cust.to_dict()
    }), 200

@customer_bp.route("/<identifier>/predictions", methods=["GET"])
@login_required
def get_customer_prediction_history(identifier):
    customer = get_customer_by_code_or_id(identifier)
    if not customer:
        return jsonify({"success": False, "message": "Customer not found."}), 404
        
    preds = Prediction.query.filter_by(customer_id=customer.id).order_by(Prediction.predicted_at.desc()).all()
    return jsonify({
        "success": True,
        "data": [p.to_dict() for p in preds]
    }), 200
