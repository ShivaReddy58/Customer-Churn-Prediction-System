import pandas as pd

def create_features(df):
    """Advanced feature engineering"""
    # Interaction features
    df['Tenure_MonthlyCharges'] = df['tenure'] * df['MonthlyCharges']
    df['Avg_Charges'] = df['TotalCharges'] / (df['tenure'] + 1e-5)
    df['Senior_Tenure'] = df['SeniorCitizen'] * df['tenure']
    
    # Binning
    df['Tenure_Group'] = pd.cut(df['tenure'], bins=[0, 12, 24, 48, 72, 100], 
                               labels=[0,1,2,3,4], include_lowest=True).astype(int)
    
    return df
