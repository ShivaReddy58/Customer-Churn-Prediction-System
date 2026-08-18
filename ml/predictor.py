import pandas as pd
import numpy as np
from ml.preprocessing import (
    ALL_MODEL_FEATURES,
    standardize_dataframe
)

def prepare_single_customer_df(customer_dict):
    """
    Constructs a 1-row DataFrame containing all expected model features.
    """
    row = {}
    for col in ALL_MODEL_FEATURES:
        val = customer_dict.get(col)
        if val is None:
            # Check alternative naming
            pascal = "".join([part.capitalize() for part in col.split("_")])
            val = customer_dict.get(pascal)
            if val is None:
                # Default values
                if col in ("tenure", "monthly_charges", "total_charges"):
                    val = 0
                elif col == "senior_citizen":
                    val = 0
                elif col == "gender":
                    val = "Male"
                elif col == "contract":
                    val = "Month-to-month"
                elif col == "payment_method":
                    val = "Electronic check"
                elif col == "internet_service":
                    val = "DSL"
                else:
                    val = "No"
        row[col] = val
        
    df = pd.DataFrame([row])
    return standardize_dataframe(df)

def generate_risk_factors(customer_dict, churn_prob):
    """
    Generates explainable factor breakdowns based on customer attributes and churn probability.
    """
    factors = []
    
    # 1. Contract
    contract = str(customer_dict.get("contract", "")).strip()
    if contract == "Month-to-month":
        factors.append({
            "factor_name": "Month-to-Month Contract",
            "factor_value": contract,
            "influence_score": 35.0,
            "influence_level": "HIGH",
            "direction": "INCREASES_RISK"
        })
    elif "Two year" in contract:
        factors.append({
            "factor_name": "Long-Term Contract (2-Year)",
            "factor_value": contract,
            "influence_score": 25.0,
            "influence_level": "HIGH",
            "direction": "DECREASES_RISK"
        })
        
    # 2. Tenure
    try:
        tenure = int(customer_dict.get("tenure", 0))
    except (ValueError, TypeError):
        tenure = 0
    if tenure <= 6:
        factors.append({
            "factor_name": "New Customer (Low Tenure)",
            "factor_value": f"{tenure} months",
            "influence_score": 25.0,
            "influence_level": "HIGH",
            "direction": "INCREASES_RISK"
        })
    elif tenure > 36:
        factors.append({
            "factor_name": "Loyal Customer (High Tenure)",
            "factor_value": f"{tenure} months",
            "influence_score": 20.0,
            "influence_level": "MEDIUM",
            "direction": "DECREASES_RISK"
        })

    # 3. Monthly Charges
    try:
        monthly = float(customer_dict.get("monthly_charges", 0.0))
    except (ValueError, TypeError):
        monthly = 0.0
    if monthly >= 80.0:
        factors.append({
            "factor_name": "Higher Monthly Charges",
            "factor_value": f"${monthly:.2f}",
            "influence_score": 20.0,
            "influence_level": "MEDIUM",
            "direction": "INCREASES_RISK"
        })
        
    # 4. Tech Support & Online Security
    tech_support = str(customer_dict.get("tech_support", "")).strip()
    if tech_support == "No":
        factors.append({
            "factor_name": "No Technical Support Plan",
            "factor_value": "No",
            "influence_score": 18.0,
            "influence_level": "MEDIUM",
            "direction": "INCREASES_RISK"
        })
        
    online_security = str(customer_dict.get("online_security", "")).strip()
    if online_security == "No":
        factors.append({
            "factor_name": "No Online Security Package",
            "factor_value": "No",
            "influence_score": 15.0,
            "influence_level": "MEDIUM",
            "direction": "INCREASES_RISK"
        })
        
    # 5. Payment Method
    payment = str(customer_dict.get("payment_method", "")).strip()
    if "Electronic check" in payment:
        factors.append({
            "factor_name": "Payment via Electronic Check",
            "factor_value": payment,
            "influence_score": 15.0,
            "influence_level": "LOW",
            "direction": "INCREASES_RISK"
        })
    elif "automatic" in payment.lower():
        factors.append({
            "factor_name": "Automated Payment Enrolled",
            "factor_value": payment,
            "influence_score": 12.0,
            "influence_level": "LOW",
            "direction": "DECREASES_RISK"
        })
        
    # 6. Internet Service
    internet = str(customer_dict.get("internet_service", "")).strip()
    if internet == "Fiber optic":
        factors.append({
            "factor_name": "Fiber Optic Service (High churn tier)",
            "factor_value": internet,
            "influence_score": 14.0,
            "influence_level": "LOW",
            "direction": "INCREASES_RISK"
        })
        
    return factors

def generate_recommendations(customer_dict, risk_level, priority_level):
    """
    Produces deterministic retention recommendations aligned with customer features.
    """
    recs = []
    contract = str(customer_dict.get("contract", "")).strip()
    tech_support = str(customer_dict.get("tech_support", "")).strip()
    payment = str(customer_dict.get("payment_method", "")).strip()
    
    try:
        monthly = float(customer_dict.get("monthly_charges", 0))
    except (ValueError, TypeError):
        monthly = 0.0
        
    try:
        tenure = int(customer_dict.get("tenure", 0))
    except (ValueError, TypeError):
        tenure = 0
        
    if contract == "Month-to-month":
        if priority_level == "CRITICAL":
            recs.append("Offer 1-Year or 2-Year Contract with 20% annual discount")
        else:
            recs.append("Offer annual contract incentive with 10% rate lock")
            
    if tech_support == "No":
        recs.append("Offer 3-month complimentary VIP technical support bundle")
        
    if monthly > 75.0:
        recs.append("Review billing package and propose loyalty rate adjustment")
        
    if tenure <= 6:
        recs.append("Schedule onboarding success check-in to boost early satisfaction")
        
    if "Electronic check" in payment:
        recs.append("Incentivize switch to Auto-Pay with $5 monthly bill credit")
        
    if not recs:
        recs.append("Perform routine account wellness review and verify satisfaction")
        
    return recs

def predict_single_customer(pipeline, customer_dict):
    """
    Runs inference for a single customer dictionary through the active pipeline.
    """
    df = prepare_single_customer_df(customer_dict)
    
    if hasattr(pipeline, "predict_proba"):
        prob = float(pipeline.predict_proba(df[ALL_MODEL_FEATURES])[0, 1])
    else:
        pred = int(pipeline.predict(df[ALL_MODEL_FEATURES])[0])
        prob = 1.0 if pred == 1 else 0.0
        
    return prob
