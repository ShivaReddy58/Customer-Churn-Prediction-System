import os
import joblib
from extensions import db
from models_db.model_version import ModelVersion
from config import Config

_cached_pipeline = None
_cached_version_id = None

def get_active_model_version():
    """Returns the ModelVersion record currently flagged as active in DB."""
    return ModelVersion.query.filter_by(is_active=True).first()

def get_active_pipeline():
    """Loads and caches the active Scikit-learn Pipeline from disk."""
    global _cached_pipeline, _cached_version_id
    
    active_mv = get_active_model_version()
    if not active_mv:
        # Check if fallback pipeline file exists
        default_path = os.path.join(Config.MODEL_FOLDER, "churn_pipeline.joblib")
        if os.path.exists(default_path):
            if _cached_pipeline is None:
                _cached_pipeline = joblib.load(default_path)
            return _cached_pipeline, None
        return None, None
        
    if _cached_pipeline is not None and _cached_version_id == active_mv.id:
        return _cached_pipeline, active_mv
        
    if os.path.exists(active_mv.model_path):
        _cached_pipeline = joblib.load(active_mv.model_path)
        _cached_version_id = active_mv.id
        return _cached_pipeline, active_mv
        
    default_path = os.path.join(Config.MODEL_FOLDER, "churn_pipeline.joblib")
    if os.path.exists(default_path):
        _cached_pipeline = joblib.load(default_path)
        _cached_version_id = active_mv.id
        return _cached_pipeline, active_mv
        
    return None, None

def set_active_model(model_version_id, user_id=None):
    """
    Activates a specific model version and deactivates all others in a single transaction.
    """
    global _cached_pipeline, _cached_version_id
    
    # Deactivate all
    ModelVersion.query.update({ModelVersion.is_active: False})
    
    target = ModelVersion.query.get(model_version_id)
    if not target:
        raise ValueError(f"ModelVersion with ID {model_version_id} not found.")
        
    target.is_active = True
    db.session.commit()
    
    # Invalidate cache so next predict call reloads
    _cached_pipeline = None
    _cached_version_id = None
    
    return target
