from src.data_preprocessing import load_and_preprocess
from src.feature_engineering import create_features
from src.model_training import train_advanced_models
from sklearn.model_selection import train_test_split
import joblib
import os
from src.config import Config

# Create directories
os.makedirs('models', exist_ok=True)

# Load and preprocess
df, encoders = load_and_preprocess('data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv')
df = create_features(df)

X = df.drop(Config.TARGET, axis=1)
y = df[Config.TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=Config.TEST_SIZE, random_state=Config.RANDOM_STATE
)

print("Training advanced model...")
model = train_advanced_models(X_train, y_train)

# Save model and encoders
joblib.dump(model, 'models/churn_model.pkl')
joblib.dump(encoders, 'models/encoders.pkl')
print("[SUCCESS] Model training and encoders completed and saved!")
