import io
import csv
from datetime import datetime
from models_db.customer import Customer
from models_db.prediction import Prediction
from models_db.retention_case import RetentionCase
from models_db.user import User

def generate_customer_risk_csv(risk_filter=None):
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        "Customer ID", "Full Name", "Email", "Contract", "Tenure",
        "Monthly Charges", "Total Charges", "Churn Probability", "Risk Level",
        "Customer Value Score", "Priority Score", "Priority Level", "Status"
    ])
    
    query = Customer.query
    customers = query.all()
    
    for c in customers:
        latest_pred = c.predictions[0] if c.predictions else None
        if risk_filter and latest_pred and latest_pred.risk_level != risk_filter:
            continue
            
        prob = f"{latest_pred.churn_probability:.4f}" if latest_pred else "N/A"
        r_level = latest_pred.risk_level if latest_pred else "N/A"
        p_score = latest_pred.priority_score if latest_pred else "N/A"
        p_level = latest_pred.priority_level if latest_pred else "N/A"
        
        writer.writerow([
            c.customer_id,
            c.full_name,
            c.email or "",
            c.contract,
            c.tenure,
            f"{c.monthly_charges:.2f}" if c.monthly_charges else "0.00",
            f"{c.total_charges:.2f}" if c.total_charges else "0.00",
            prob,
            r_level,
            c.customer_value_score,
            p_score,
            p_level,
            c.customer_status
        ])
        
    output.seek(0)
    return output.getvalue()

def generate_retention_performance_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        "Case Number", "Customer ID", "Customer Name", "Priority Level",
        "Priority Score", "Assigned Agent", "Status", "Opened At", "Closed At",
        "Resolution", "Resolution Notes"
    ])
    
    cases = RetentionCase.query.order_by(RetentionCase.opened_at.desc()).all()
    for cs in cases:
        writer.writerow([
            cs.case_number,
            cs.customer.customer_id if cs.customer else "",
            cs.customer.full_name if cs.customer else "",
            cs.priority_level,
            cs.priority_score,
            cs.assigned_agent.full_name if cs.assigned_agent else "Unassigned",
            cs.status,
            cs.opened_at.strftime("%Y-%m-%d %H:%M") if cs.opened_at else "",
            cs.closed_at.strftime("%Y-%m-%d %H:%M") if cs.closed_at else "",
            cs.resolution or "",
            cs.resolution_notes or ""
        ])
        
    output.seek(0)
    return output.getvalue()
