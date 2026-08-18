import pandas as pd
from datetime import datetime
from extensions import db
from models_db.customer import Customer
from models_db.prediction import Prediction, PredictionFactor
from models_db.model_version import ModelVersion
from ml.model_manager import get_active_pipeline
from ml.predictor import (
    predict_single_customer,
    generate_risk_factors,
    generate_recommendations,
    prepare_single_customer_df
)
from ml.preprocessing import ALL_MODEL_FEATURES, standardize_dataframe
from services.priority_service import (
    classify_risk_level,
    calculate_customer_value_score,
    calculate_retention_priority
)
from services.audit_service import log_audit_event

def run_prediction_for_customer(customer_id_or_obj, user_id=None):
    """
    Executes end-to-end ML prediction for a persistent Customer in the database,
    saves the prediction and factors, and returns the response payload.
    """
    if isinstance(customer_id_or_obj, Customer):
        customer = customer_id_or_obj
    else:
        if str(customer_id_or_obj).isdigit():
            customer = Customer.query.get(int(customer_id_or_obj))
        else:
            customer = Customer.query.filter_by(customer_id=str(customer_id_or_obj)).first()
            
    if not customer:
        raise ValueError("Customer not found.")
        
    pipeline, model_ver = get_active_pipeline()
    if not pipeline:
        raise RuntimeError("No active prediction model is available. Please train or activate a model.")
        
    cust_dict = customer.to_dict()
    
    # 1. Inference
    churn_prob = predict_single_customer(pipeline, cust_dict)
    predicted_class = "CHURN" if churn_prob >= 0.50 else "RETAINED"
    
    # 2. Risk Classification
    risk_level = classify_risk_level(churn_prob)
    
    # 3. Value & Priority Calculation
    val_score = calculate_customer_value_score(
        customer.monthly_charges, customer.total_charges, customer.tenure
    )
    customer.customer_value_score = val_score
    
    priority_info = calculate_retention_priority(
        churn_probability=churn_prob,
        customer_value_score=val_score,
        contract=customer.contract,
        payment_method=customer.payment_method,
        complaints_last_90_days=customer.complaints_last_90_days
    )
    
    # 4. Save Prediction Record
    pred_record = Prediction(
        customer_id=customer.id,
        model_version_id=model_ver.id if model_ver else None,
        churn_probability=churn_prob,
        predicted_class=predicted_class,
        risk_level=risk_level,
        priority_score=priority_info["priority_score"],
        priority_level=priority_info["priority_level"],
        customer_value_score=val_score,
        recommended_contact_window=priority_info["recommended_contact_window"],
        created_by=user_id,
        predicted_at=datetime.utcnow()
    )
    db.session.add(pred_record)
    db.session.flush() # get pred_record.id
    
    # 5. Generate & Save Factors
    raw_factors = generate_risk_factors(cust_dict, churn_prob)
    for f in raw_factors:
        factor_row = PredictionFactor(
            prediction_id=pred_record.id,
            factor_name=f["factor_name"],
            factor_value=f["factor_value"],
            influence_score=f["influence_score"],
            influence_level=f["influence_level"],
            direction=f["direction"]
        )
        db.session.add(factor_row)
        
    db.session.commit()
    
    # 6. Recommendations
    recommendations = generate_recommendations(
        cust_dict, risk_level, priority_info["priority_level"]
    )
    
    log_audit_event(
        "PREDICTION_RUN",
        "PREDICTIONS",
        "Prediction",
        pred_record.id,
        None,
        {"customer_id": customer.customer_id, "churn_probability": churn_prob, "risk_level": risk_level},
        user_id=user_id
    )
    
    return {
        "prediction_id": pred_record.id,
        "customer_id": customer.customer_id,
        "customer_name": customer.full_name,
        "churn_probability": round(churn_prob, 4),
        "churn_percentage": round(churn_prob * 100, 1),
        "predicted_class": predicted_class,
        "risk_level": risk_level,
        "customer_value_score": val_score,
        "priority_score": priority_info["priority_score"],
        "priority_level": priority_info["priority_level"],
        "recommended_contact_window": priority_info["recommended_contact_window"],
        "priority_components": priority_info["components"],
        "factors": raw_factors,
        "recommended_actions": recommendations,
        "model_version": model_ver.version_name if model_ver else "Default Pipeline",
        "predicted_at": pred_record.predicted_at.isoformat()
    }

def run_direct_prediction(customer_dict):
    """
    Inference without requiring a pre-existing Customer in DB (for direct predictor form).
    """
    pipeline, model_ver = get_active_pipeline()
    if not pipeline:
        raise RuntimeError("No active prediction model is available. Please train or activate a model.")
        
    churn_prob = predict_single_customer(pipeline, customer_dict)
    predicted_class = "CHURN" if churn_prob >= 0.50 else "RETAINED"
    risk_level = classify_risk_level(churn_prob)
    
    val_score = calculate_customer_value_score(
        customer_dict.get("monthly_charges"),
        customer_dict.get("total_charges"),
        customer_dict.get("tenure")
    )
    
    priority_info = calculate_retention_priority(
        churn_probability=churn_prob,
        customer_value_score=val_score,
        contract=customer_dict.get("contract"),
        payment_method=customer_dict.get("payment_method"),
        complaints_last_90_days=customer_dict.get("complaints_last_90_days", 0)
    )
    
    raw_factors = generate_risk_factors(customer_dict, churn_prob)
    recommendations = generate_recommendations(
        customer_dict, risk_level, priority_info["priority_level"]
    )
    
    return {
        "churn_probability": round(churn_prob, 4),
        "churn_percentage": round(churn_prob * 100, 1),
        "predicted_class": predicted_class,
        "risk_level": risk_level,
        "customer_value_score": val_score,
        "priority_score": priority_info["priority_score"],
        "priority_level": priority_info["priority_level"],
        "recommended_contact_window": priority_info["recommended_contact_window"],
        "factors": raw_factors,
        "recommended_actions": recommendations,
        "model_version": model_ver.version_name if model_ver else "Default Pipeline"
    }

def bulk_predict_dataset(df_raw, user_id=None):
    """
    Scores all rows in a DataFrame, saves customers & predictions to DB, and returns summary stats.
    """
    pipeline, model_ver = get_active_pipeline()
    if not pipeline:
        raise RuntimeError("No active prediction model is available. Please train or activate a model.")
        
    df = standardize_dataframe(df_raw)
    
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    total = len(df)
    
    # Process in batches
    for idx, row in df.iterrows():
        cust_id = str(row.get("customer_id") or f"BULK-{10000 + idx}")
        customer = Customer.query.filter_by(customer_id=cust_id).first()
        
        row_dict = row.to_dict()
        monthly = float(row.get("monthly_charges", 0.0))
        total_ch = float(row.get("total_charges", 0.0))
        tenure = int(row.get("tenure", 0))
        val_score = calculate_customer_value_score(monthly, total_ch, tenure)
        
        if not customer:
            customer = Customer(
                customer_id=cust_id,
                full_name=f"Customer {cust_id}",
                email=f"{cust_id.lower()}@telecom.example.com",
                phone="555-0199",
                gender=str(row.get("gender", "Male")),
                senior_citizen=int(row.get("senior_citizen", 0)),
                partner=str(row.get("partner", "No")),
                dependents=str(row.get("dependents", "No")),
                tenure=tenure,
                phone_service=str(row.get("phone_service", "Yes")),
                multiple_lines=str(row.get("multiple_lines", "No")),
                internet_service=str(row.get("internet_service", "DSL")),
                online_security=str(row.get("online_security", "No")),
                online_backup=str(row.get("online_backup", "No")),
                device_protection=str(row.get("device_protection", "No")),
                tech_support=str(row.get("tech_support", "No")),
                streaming_tv=str(row.get("streaming_tv", "No")),
                streaming_movies=str(row.get("streaming_movies", "No")),
                contract=str(row.get("contract", "Month-to-month")),
                paperless_billing=str(row.get("paperless_billing", "Yes")),
                payment_method=str(row.get("payment_method", "Electronic check")),
                monthly_charges=monthly,
                total_charges=total_ch,
                customer_value_score=val_score
            )
            db.session.add(customer)
            db.session.flush()
            
        # Predict
        prob = predict_single_customer(pipeline, row_dict)
        r_level = classify_risk_level(prob)
        p_info = calculate_retention_priority(
            churn_probability=prob,
            customer_value_score=val_score,
            contract=customer.contract,
            payment_method=customer.payment_method,
            complaints_last_90_days=0
        )
        
        counts[r_level.lower()] += 1
        
        pred = Prediction(
            customer_id=customer.id,
            model_version_id=model_ver.id if model_ver else None,
            churn_probability=prob,
            predicted_class="CHURN" if prob >= 0.5 else "RETAINED",
            risk_level=r_level,
            priority_score=p_info["priority_score"],
            priority_level=p_info["priority_level"],
            customer_value_score=val_score,
            recommended_contact_window=p_info["recommended_contact_window"],
            created_by=user_id
        )
        db.session.add(pred)
        
    db.session.commit()
    
    return {
        "customers_analysed": total,
        "critical": counts["critical"],
        "high": counts["high"],
        "medium": counts["medium"],
        "low": counts["low"]
    }
