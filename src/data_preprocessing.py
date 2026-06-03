import pandas as pd
from sklearn.preprocessing import LabelEncoder

def load_and_preprocess(data_path):
    """Load and preprocess the Telco Customer Churn dataset"""
    df = pd.read_csv(data_path)
    df = df.drop('customerID', axis=1)
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df = df.dropna()
    
    # Encode categorical variables
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    le_dict = {}
    for col in categorical_cols:
        if col != 'Churn':
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            le_dict[col] = le
    
    # Encode target
    df['Churn'] = df['Churn'].map({'Yes': 1, 'No': 0})
    return df, le_dict
