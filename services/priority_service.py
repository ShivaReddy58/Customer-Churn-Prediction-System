from models_db.system_setting import SystemSetting

def get_setting_float(key, default_val):
    try:
        s = SystemSetting.query.filter_by(setting_key=key).first()
        if s:
            return float(s.setting_value)
    except Exception:
        pass
    return default_val

def classify_risk_level(churn_probability):
    """
    Classifies churn probability into CRITICAL, HIGH, MEDIUM, LOW using system settings.
    """
    crit_thresh = get_setting_float("critical_risk_threshold", 0.85)
    high_thresh = get_setting_float("high_risk_threshold", 0.65)
    med_thresh = get_setting_float("medium_risk_threshold", 0.40)
    
    if churn_probability >= crit_thresh:
        return "CRITICAL"
    elif churn_probability >= high_thresh:
        return "HIGH"
    elif churn_probability >= med_thresh:
        return "MEDIUM"
    return "LOW"

def calculate_customer_value_score(monthly_charges, total_charges, tenure):
    """
    Calculates a transparent business customer value score from 0-100.
    Inputs: monthly_charges (0-120), total_charges (0-8000), tenure (0-72 months).
    """
    try:
        monthly = float(monthly_charges or 0.0)
        total = float(total_charges or 0.0)
        ten = int(tenure or 0)
    except (ValueError, TypeError):
        monthly, total, ten = 0.0, 0.0, 0
        
    monthly_score = min(100.0, (monthly / 120.0) * 100.0)
    tenure_score = min(100.0, (ten / 72.0) * 100.0)
    total_score = min(100.0, (total / 8000.0) * 100.0)
    
    val_score = (monthly_score * 0.45) + (total_score * 0.30) + (tenure_score * 0.25)
    return max(1, min(100, round(val_score)))

def calculate_contract_score(contract):
    c = str(contract or "").strip().lower()
    if "month" in c:
        return 100
    elif "one" in c:
        return 50
    elif "two" in c:
        return 20
    return 60

def calculate_payment_score(payment_method):
    p = str(payment_method or "").strip().lower()
    if "electronic check" in p:
        return 80
    elif "mailed check" in p:
        return 50
    elif "bank transfer" in p or "credit card" in p or "automatic" in p:
        return 25
    return 40

def calculate_complaint_score(complaints_count):
    try:
        cnt = int(complaints_count or 0)
    except (ValueError, TypeError):
        cnt = 0
    if cnt <= 0:
        return 0
    elif cnt == 1:
        return 25
    elif cnt == 2:
        return 50
    elif cnt == 3:
        return 75
    return 100

def classify_priority_level(priority_score):
    if priority_score >= 80:
        return "CRITICAL"
    elif priority_score >= 60:
        return "HIGH"
    elif priority_score >= 40:
        return "MEDIUM"
    return "LOW"

def get_recommended_contact_window(priority_level):
    if priority_level == "CRITICAL":
        return "Within 24 hours"
    elif priority_level == "HIGH":
        return "Within 48 hours"
    elif priority_level == "MEDIUM":
        return "Within 5 business days"
    return "Next billing cycle"

def calculate_retention_priority(churn_probability, customer_value_score, contract, payment_method, complaints_last_90_days):
    """
    Computes weighted retention priority score (0-100) and priority level.
    """
    w_churn = get_setting_float("priority_churn_weight", 0.45)
    w_val = get_setting_float("priority_value_weight", 0.25)
    w_con = get_setting_float("priority_contract_weight", 0.10)
    w_comp = get_setting_float("priority_complaint_weight", 0.10)
    w_pay = get_setting_float("priority_payment_weight", 0.10)
    
    churn_score = churn_probability * 100.0
    contract_score = calculate_contract_score(contract)
    payment_score = calculate_payment_score(payment_method)
    complaint_score = calculate_complaint_score(complaints_last_90_days)
    
    raw_priority = (
        (churn_score * w_churn) +
        (customer_value_score * w_val) +
        (contract_score * w_con) +
        (complaint_score * w_comp) +
        (payment_score * w_pay)
    )
    
    priority_score = max(1, min(100, round(raw_priority)))
    priority_level = classify_priority_level(priority_score)
    contact_window = get_recommended_contact_window(priority_level)
    
    return {
        "priority_score": priority_score,
        "priority_level": priority_level,
        "recommended_contact_window": contact_window,
        "components": {
            "churn_score": round(churn_score, 1),
            "customer_value_score": customer_value_score,
            "contract_score": contract_score,
            "payment_score": payment_score,
            "complaint_score": complaint_score
        }
    }
