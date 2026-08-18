import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

NUMERICAL_FEATURES = ["tenure", "monthly_charges", "total_charges"]

CATEGORICAL_FEATURES = [
    "gender",
    "senior_citizen",
    "partner",
    "dependents",
    "phone_service",
    "multiple_lines",
    "internet_service",
    "online_security",
    "online_backup",
    "device_protection",
    "tech_support",
    "streaming_tv",
    "streaming_movies",
    "contract",
    "paperless_billing",
    "payment_method"
]

ALL_MODEL_FEATURES = NUMERICAL_FEATURES + CATEGORICAL_FEATURES

# Mapping dictionary for Telco dataset headers (PascalCase -> snake_case)
COLUMN_MAPPING = {
    "customerID": "customer_id",
    "gender": "gender",
    "SeniorCitizen": "senior_citizen",
    "Partner": "partner",
    "Dependents": "dependents",
    "tenure": "tenure",
    "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines",
    "InternetService": "internet_service",
    "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection",
    "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "Contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "TotalCharges": "total_charges",
    "Churn": "churn"
}

def standardize_dataframe(df):
    """
    Standardizes column names and types for preprocessing.
    Accepts raw Telco dataset format or database dictionary format.
    """
    data = df.copy()
    
    # Rename columns if needed
    rename_dict = {}
    for col in data.columns:
        if col in COLUMN_MAPPING:
            rename_dict[col] = COLUMN_MAPPING[col]
        else:
            # normalize snake_case
            clean_col = col.strip().lower().replace(" ", "_")
            if clean_col in ALL_MODEL_FEATURES or clean_col in ("churn", "customer_id"):
                rename_dict[col] = clean_col
    data.rename(columns=rename_dict, inplace=True)
    
    # Handle TotalCharges if strings/spaces
    if "total_charges" in data.columns:
        data["total_charges"] = pd.to_numeric(data["total_charges"], errors="coerce")
        data["total_charges"] = data["total_charges"].fillna(0.0)
        
    if "monthly_charges" in data.columns:
        data["monthly_charges"] = pd.to_numeric(data["monthly_charges"], errors="coerce")
        data["monthly_charges"] = data["monthly_charges"].fillna(0.0)
        
    if "tenure" in data.columns:
        data["tenure"] = pd.to_numeric(data["tenure"], errors="coerce")
        data["tenure"] = data["tenure"].fillna(0).astype(int)
        
    if "senior_citizen" in data.columns:
        data["senior_citizen"] = data["senior_citizen"].astype(str)
        
    return data

def build_preprocessor():
    """
    Builds the Scikit-learn ColumnTransformer for numerical and categorical features.
    """
    num_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    
    cat_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", num_pipeline, NUMERICAL_FEATURES),
            ("cat", cat_pipeline, CATEGORICAL_FEATURES)
        ],
        remainder="drop"
    )
    return preprocessor
