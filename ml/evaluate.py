import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

def evaluate_model(pipeline, X_test, y_test):
    """
    Evaluates a trained pipeline on test data and returns performance metrics.
    """
    y_pred = pipeline.predict(X_test)
    
    # Check if predict_proba is available
    if hasattr(pipeline, "predict_proba"):
        y_proba = pipeline.predict_proba(X_test)[:, 1]
        try:
            auc = roc_auc_score(y_test, y_proba)
        except Exception:
            auc = 0.0
    else:
        auc = 0.0
        
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    return {
        "accuracy": round(float(acc), 4),
        "precision_score": round(float(prec), 4),
        "recall_score": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "roc_auc": round(float(auc), 4),
        "confusion_matrix": cm
    }
