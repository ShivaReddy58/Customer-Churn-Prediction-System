import os
import pandas as pd
from datetime import datetime
from flask import Blueprint, request, jsonify, session
from werkzeug.utils import secure_filename
from extensions import db
from models_db.dataset_upload import DatasetUpload
from models_db.model_version import ModelVersion
from ml.preprocessing import standardize_dataframe, ALL_MODEL_FEATURES
from ml.train import train_and_compare_models
from ml.model_manager import set_active_model, get_active_pipeline, get_active_model_version
from ml.feature_analysis import get_feature_importances
from services.prediction_service import bulk_predict_dataset
from services.permission_service import login_required, permission_required
from services.audit_service import log_audit_event
from config import Config

analyst_bp = Blueprint("analyst", __name__, url_prefix="/api")

ALLOWED_EXTENSIONS = {"csv"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@analyst_bp.route("/datasets/upload", methods=["POST"])
@login_required
@permission_required("TRAIN_MODEL")
def upload_dataset():
    if "file" not in request.files:
        return jsonify({"success": False, "message": "No file uploaded in form 'file' field."}), 400
        
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"success": False, "message": "No file selected."}), 400
        
    if not allowed_file(file.filename):
        return jsonify({"success": False, "message": "Only .csv files are supported."}), 400
        
    orig_name = secure_filename(file.filename)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    stored_name = f"{timestamp}_{orig_name}"
    
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    save_path = os.path.join(Config.UPLOAD_FOLDER, stored_name)
    file.save(save_path)
    
    file_size = os.path.getsize(save_path)
    
    # Read basic rows count
    try:
        df = pd.read_csv(save_path)
        total_rows = len(df)
    except Exception as e:
        return jsonify({"success": False, "message": f"Error reading CSV: {str(e)}"}), 400
        
    upload_rec = DatasetUpload(
        original_filename=orig_name,
        stored_filename=stored_name,
        file_path=save_path,
        file_size=file_size,
        total_rows=total_rows,
        status="UPLOADED",
        uploaded_by=session.get("user_id")
    )
    db.session.add(upload_rec)
    db.session.commit()
    
    log_audit_event("DATASET_UPLOADED", "DATASETS", "DatasetUpload", upload_rec.id, None, upload_rec.to_dict())
    return jsonify({
        "success": True,
        "message": "Dataset uploaded successfully",
        "data": upload_rec.to_dict()
    }), 201

@analyst_bp.route("/datasets", methods=["GET"])
@login_required
def list_datasets():
    datasets = DatasetUpload.query.order_by(DatasetUpload.uploaded_at.desc()).all()
    return jsonify({
        "success": True,
        "data": [d.to_dict() for d in datasets]
    }), 200

@analyst_bp.route("/datasets/<int:dataset_id>/validate", methods=["POST"])
@login_required
@permission_required("TRAIN_MODEL")
def validate_dataset(dataset_id):
    upload_rec = DatasetUpload.query.get_or_404(dataset_id)
    
    if not os.path.exists(upload_rec.file_path):
        return jsonify({"success": False, "message": "Dataset file not found on disk."}), 404
        
    try:
        df = pd.read_csv(upload_rec.file_path)
        total_rows = len(df)
        
        # Missing values & duplicates
        missing_count = int(df.isnull().sum().sum())
        duplicate_count = int(df.duplicated().sum())
        
        # Standardize check
        clean_df = standardize_dataframe(df)
        missing_cols = [c for c in ALL_MODEL_FEATURES if c not in clean_df.columns]
        
        invalid_rows = 0
        if "total_charges" in clean_df.columns:
            invalid_rows += int(clean_df["total_charges"].isna().sum())
            
        valid_rows = max(0, total_rows - invalid_rows - duplicate_count)
        
        upload_rec.valid_rows = valid_rows
        upload_rec.invalid_rows = invalid_rows
        upload_rec.missing_values = missing_count
        upload_rec.duplicate_rows = duplicate_count
        upload_rec.status = "VALIDATED" if not missing_cols else "INVALID"
        
        db.session.commit()
        
        issues = []
        if missing_cols:
            issues.append(f"Missing expected model columns: {', '.join(missing_cols)}")
        if duplicate_count > 0:
            issues.append(f"Found {duplicate_count} duplicate rows.")
            
        return jsonify({
            "success": True,
            "data": {
                "dataset_id": upload_rec.id,
                "total_rows": total_rows,
                "valid_rows": valid_rows,
                "invalid_rows": invalid_rows,
                "missing_values": missing_count,
                "duplicate_rows": duplicate_count,
                "status": upload_rec.status,
                "issues": issues
            }
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": f"Validation failed: {str(e)}"}), 500

@analyst_bp.route("/datasets/<int:dataset_id>/predict", methods=["POST"])
@login_required
@permission_required("RUN_PREDICTION")
def bulk_predict_route(dataset_id):
    upload_rec = DatasetUpload.query.get_or_404(dataset_id)
    if not os.path.exists(upload_rec.file_path):
        return jsonify({"success": False, "message": "Dataset file missing."}), 404
        
    try:
        df = pd.read_csv(upload_rec.file_path)
        summary = bulk_predict_dataset(df, user_id=session.get("user_id"))
        upload_rec.status = "PROCESSED"
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "Bulk dataset scoring complete",
            "data": summary
        }), 200
    except RuntimeError as re:
        return jsonify({"success": False, "message": str(re)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": f"Bulk prediction failed: {str(e)}"}), 500

@analyst_bp.route("/ml/train", methods=["POST"])
@login_required
@permission_required("TRAIN_MODEL")
def train_model_route():
    data = request.get_json() or {}
    dataset_id = data.get("dataset_id")
    
    csv_path = None
    if dataset_id:
        ds = DatasetUpload.query.get(dataset_id)
        if ds and os.path.exists(ds.file_path):
            csv_path = ds.file_path
            
    if not csv_path:
        # Fallback to local raw Telco dataset
        default_raw = os.path.join("data", "raw", "WA_Fn-UseC_-Telco-Customer-Churn.csv")
        if os.path.exists(default_raw):
            csv_path = default_raw
        else:
            return jsonify({"success": False, "message": "No valid training dataset found."}), 400
            
    try:
        df = pd.read_csv(csv_path)
        metadata = train_and_compare_models(df, model_folder=Config.MODEL_FOLDER)
        
        # Save ModelVersion to DB
        mv = ModelVersion(
            version_name=metadata["version_name"],
            algorithm=metadata["algorithm"],
            model_path=metadata["model_path"],
            accuracy=metadata["accuracy"],
            precision_score=metadata["precision_score"],
            recall_score=metadata["recall_score"],
            f1_score=metadata["f1_score"],
            roc_auc=metadata["roc_auc"],
            training_rows=metadata["training_rows"],
            is_active=True, # activate newly trained model
            created_by=session.get("user_id")
        )
        
        # Deactivate older models
        ModelVersion.query.update({ModelVersion.is_active: False})
        db.session.add(mv)
        db.session.commit()
        
        log_audit_event("MODEL_TRAINED", "MACHINE_LEARNING", "ModelVersion", mv.id, None, mv.to_dict())
        
        return jsonify({
            "success": True,
            "message": f"Model trained and activated successfully using {metadata['algorithm']}",
            "data": mv.to_dict(),
            "comparison": metadata["all_candidates"]
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": f"Training failed: {str(e)}"}), 500

@analyst_bp.route("/ml/models", methods=["GET"])
@login_required
def list_models():
    models = ModelVersion.query.order_by(ModelVersion.created_at.desc()).all()
    return jsonify({
        "success": True,
        "data": [m.to_dict() for m in models]
    }), 200

@analyst_bp.route("/ml/models/<int:model_id>", methods=["GET"])
@login_required
def get_model(model_id):
    mv = ModelVersion.query.get_or_404(model_id)
    return jsonify({
        "success": True,
        "data": mv.to_dict()
    }), 200

@analyst_bp.route("/ml/models/<int:model_id>/activate", methods=["PATCH"])
@login_required
@permission_required("TRAIN_MODEL")
def activate_model_route(model_id):
    try:
        mv = set_active_model(model_id, user_id=session.get("user_id"))
        log_audit_event("MODEL_ACTIVATED", "MACHINE_LEARNING", "ModelVersion", mv.id, None, mv.to_dict())
        return jsonify({
            "success": True,
            "message": f"Model {mv.version_name} activated successfully",
            "data": mv.to_dict()
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@analyst_bp.route("/ml/features", methods=["GET"])
@login_required
def get_model_features():
    pipeline, _ = get_active_pipeline()
    if not pipeline:
        return jsonify({"success": True, "data": []}), 200
        
    features = get_feature_importances(pipeline)
    return jsonify({
        "success": True,
        "data": features
    }), 200
