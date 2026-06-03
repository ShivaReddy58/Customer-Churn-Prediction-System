from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
import joblib
from src.config import Config

def train_advanced_models(X_train, y_train):
    """Train advanced ensemble model"""
    # Handle class imbalance
    smote = SMOTE(random_state=Config.RANDOM_STATE)
    X_train_bal, y_train_bal = smote.fit_resample(X_train, y_train)
    
    # Base models
    rf = RandomForestClassifier(random_state=Config.RANDOM_STATE)
    gb = GradientBoostingClassifier(random_state=Config.RANDOM_STATE)
    lr = LogisticRegression(max_iter=1000, random_state=Config.RANDOM_STATE)
    
    # Voting Ensemble
    ensemble = VotingClassifier(
        estimators=[('rf', rf), ('gb', gb), ('lr', lr)], 
        voting='soft'
    )
    
    # Hyperparameter tuning
    param_grid = {
        'rf__n_estimators': [200, 300],
        'rf__max_depth': [10, 12, 15]
    }
    
    grid_search = GridSearchCV(
        ensemble, param_grid, cv=StratifiedKFold(5), 
        scoring='roc_auc', n_jobs=-1, verbose=1
    )
    grid_search.fit(X_train_bal, y_train_bal)
    
    print("Best Parameters:", grid_search.best_params_)
    return grid_search.best_estimator_
