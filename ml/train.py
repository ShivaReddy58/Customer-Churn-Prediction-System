import os
import json
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.pipeline import Pipeline

from ml.preprocessing import (
    ALL_MODEL_FEATURES,
    standardize_dataframe,
    build_preprocessor
)
from ml.evaluate import evaluate_model

def train_and_compare_models(data_df, model_folder="models"):
    """
    Trains candidate models (Logistic Regression, Random Forest, Gradient Boosting, Voting Ensemble),
    compares performance, selects the best model, and saves the artifacts.
    """
    os.makedirs(model_folder, exist_ok=True)
    
    # 1. Clean & Standardize
    df = standardize_dataframe(data_df)
    
    if "churn" not in df.columns:
        raise ValueError("Dataset does not contain a 'Churn' target column.")
        
    # Convert target to binary 0/1
    y = df["churn"].apply(lambda val: 1 if str(val).strip().lower() in ("yes", "1", "true", "churned") else 0)
    X = df[ALL_MODEL_FEATURES]
    
    # Stratified Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    
    # Define Classifiers
    lr = LogisticRegression(max_iter=1000, random_state=42)
    rf = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    gb = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
    
    voting = VotingClassifier(
        estimators=[
            ("lr", LogisticRegression(max_iter=1000, random_state=42)),
            ("rf", RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)),
            ("gb", GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42))
        ],
        voting="soft"
    )
    
    candidates = {
        "LogisticRegression": lr,
        "RandomForestClassifier": rf,
        "GradientBoostingClassifier": gb,
        "VotingClassifier": voting
    }
    
    results = {}
    best_name = None
    best_score = -1.0
    best_pipeline = None
    
    for name, clf in candidates.items():
        preprocessor = build_preprocessor()
        pipeline = Pipeline([
            ("preprocessor", preprocessor),
            ("classifier", clf)
        ])
        
        # Train
        pipeline.fit(X_train, y_train)
        
        # Evaluate
        metrics = evaluate_model(pipeline, X_test, y_test)
        results[name] = {
            "metrics": metrics,
            "pipeline": pipeline
        }
        
        # Selection criterion: ROC-AUC primarily, then F1 score
        score = metrics["roc_auc"] * 0.7 + metrics["f1_score"] * 0.3
        if score > best_score:
            best_score = score
            best_name = name
            best_pipeline = pipeline
            
    # Save the best pipeline
    pipeline_path = os.path.join(model_folder, "churn_pipeline.joblib")
    joblib.dump(best_pipeline, pipeline_path)
    
    best_metrics = results[best_name]["metrics"]
    metadata = {
        "version_name": f"v{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        "algorithm": best_name,
        "trained_at": datetime.utcnow().isoformat(),
        "training_rows": len(X_train) + len(X_test),
        "features": ALL_MODEL_FEATURES,
        "accuracy": best_metrics["accuracy"],
        "precision_score": best_metrics["precision_score"],
        "recall_score": best_metrics["recall_score"],
        "f1_score": best_metrics["f1_score"],
        "roc_auc": best_metrics["roc_auc"],
        "confusion_matrix": best_metrics["confusion_matrix"],
        "model_path": pipeline_path,
        "all_candidates": {k: v["metrics"] for k, v in results.items()}
    }
    
    metadata_path = os.path.join(model_folder, "model_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
        
    return metadata
