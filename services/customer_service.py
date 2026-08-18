from datetime import datetime
from sqlalchemy import or_, desc, asc
from extensions import db
from models_db.customer import Customer
from models_db.prediction import Prediction
from models_db.retention_case import RetentionCase
from services.priority_service import calculate_customer_value_score
from services.audit_service import log_audit_event

def get_customers_paginated(
    search=None,
    risk_level=None,
    priority_level=None,
    customer_status=None,
    contract=None,
    assigned_agent_id=None,
    sort_by="newest",
    page=1,
    per_page=20
):
    query = Customer.query
    
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Customer.customer_id.ilike(term),
                Customer.full_name.ilike(term),
                Customer.email.ilike(term),
                Customer.phone.ilike(term)
            )
        )
        
    if customer_status:
        query = query.filter(Customer.customer_status == customer_status)
        
    if contract:
        query = query.filter(Customer.contract == contract)
        
    # Filter by risk / priority from latest prediction
    if risk_level or priority_level or sort_by in ("highest_risk", "highest_priority"):
        query = query.outerjoin(Prediction, Customer.id == Prediction.customer_id)
        if risk_level:
            query = query.filter(Prediction.risk_level == risk_level)
        if priority_level:
            query = query.filter(Prediction.priority_level == priority_level)
            
    if assigned_agent_id:
        query = query.join(RetentionCase, Customer.id == RetentionCase.customer_id).filter(
            RetentionCase.assigned_agent_id == assigned_agent_id,
            RetentionCase.status.notin_(["CLOSED", "RETAINED", "CHURNED"])
        )
        
    # Sorting
    if sort_by == "highest_risk":
        query = query.order_by(desc(Prediction.churn_probability))
    elif sort_by == "highest_priority":
        query = query.order_by(desc(Prediction.priority_score))
    elif sort_by == "customer_value":
        query = query.order_by(desc(Customer.customer_value_score))
    elif sort_by == "oldest":
        query = query.order_by(asc(Customer.created_at))
    else: # newest
        query = query.order_by(desc(Customer.created_at))
        
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return {
        "items": [c.to_dict() for c in paginated.items],
        "pagination": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages
        }
    }

def get_customer_by_code_or_id(identifier):
    """Finds customer by numeric ID or unique customer_id (e.g. CUST-10842)."""
    if str(identifier).isdigit():
        c = Customer.query.get(int(identifier))
        if c:
            return c
    return Customer.query.filter_by(customer_id=str(identifier)).first()

def create_customer(data, user_id=None):
    # Auto-generate customer_id if not provided
    cust_id = data.get("customer_id")
    if not cust_id:
        count = Customer.query.count() + 1
        cust_id = f"CUST-{10000 + count}"
        
    # Check duplicate
    existing = Customer.query.filter_by(customer_id=cust_id).first()
    if existing:
        raise ValueError(f"Customer with ID {cust_id} already exists.")
        
    monthly = float(data.get("monthly_charges") or 0.0)
    total = float(data.get("total_charges") or (monthly * float(data.get("tenure") or 1)))
    tenure = int(data.get("tenure") or 0)
    
    val_score = calculate_customer_value_score(monthly, total, tenure)
    
    customer = Customer(
        customer_id=cust_id,
        full_name=data.get("full_name") or "New Customer",
        email=data.get("email"),
        phone=data.get("phone"),
        gender=data.get("gender", "Male"),
        senior_citizen=int(data.get("senior_citizen", 0)),
        partner=data.get("partner", "No"),
        dependents=data.get("dependents", "No"),
        tenure=tenure,
        phone_service=data.get("phone_service", "Yes"),
        multiple_lines=data.get("multiple_lines", "No"),
        internet_service=data.get("internet_service", "DSL"),
        online_security=data.get("online_security", "No"),
        online_backup=data.get("online_backup", "No"),
        device_protection=data.get("device_protection", "No"),
        tech_support=data.get("tech_support", "No"),
        streaming_tv=data.get("streaming_tv", "No"),
        streaming_movies=data.get("streaming_movies", "No"),
        contract=data.get("contract", "Month-to-month"),
        paperless_billing=data.get("paperless_billing", "Yes"),
        payment_method=data.get("payment_method", "Electronic check"),
        monthly_charges=monthly,
        total_charges=total,
        complaints_last_90_days=int(data.get("complaints_last_90_days", 0)),
        customer_value_score=val_score,
        customer_status=data.get("customer_status", "ACTIVE")
    )
    
    db.session.add(customer)
    db.session.commit()
    
    log_audit_event("CUSTOMER_CREATED", "CUSTOMERS", "Customer", customer.id, None, customer.to_dict(), user_id=user_id)
    return customer

def update_customer(customer_id, data, user_id=None):
    customer = get_customer_by_code_or_id(customer_id)
    if not customer:
        return None
        
    old_val = customer.to_dict()
    
    # Update fields if in data
    for field in [
        "full_name", "email", "phone", "gender", "senior_citizen", "partner", "dependents",
        "tenure", "phone_service", "multiple_lines", "internet_service", "online_security",
        "online_backup", "device_protection", "tech_support", "streaming_tv", "streaming_movies",
        "contract", "paperless_billing", "payment_method", "monthly_charges", "total_charges",
        "complaints_last_90_days", "customer_status"
    ]:
        if field in data:
            setattr(customer, field, data[field])
            
    # Recalculate customer value score
    customer.customer_value_score = calculate_customer_value_score(
        customer.monthly_charges, customer.total_charges, customer.tenure
    )
    
    db.session.commit()
    log_audit_event("CUSTOMER_UPDATED", "CUSTOMERS", "Customer", customer.id, old_val, customer.to_dict(), user_id=user_id)
    return customer
