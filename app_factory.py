import os
from flask import Flask, jsonify, render_template, send_from_directory, request
from flask_cors import CORS
from extensions import db
from config import Config
from routes import register_blueprints
from database.database_utils import check_db_connection
from ml.model_manager import get_active_pipeline

def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"success": False, "message": "Bad request", "error": str(error)}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({"success": False, "message": "Unauthorized. Please sign in."}), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({"success": False, "message": "Forbidden. Access denied."}), 403

    @app.errorhandler(404)
    def not_found(error):
        # If API route, return JSON; otherwise serve 404 or index
        if request.path.startswith("/api/"):
            return jsonify({"success": False, "message": "Resource not found"}), 404
        return render_template("shared/404.html"), 404

    @app.errorhandler(409)
    def conflict(error):
        return jsonify({"success": False, "message": "Conflict. Record already exists."}), 409

    @app.errorhandler(422)
    def unprocessable(error):
        return jsonify({"success": False, "message": "Unprocessable entity. Validation error."}), 422

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({"success": False, "message": "Internal server error."}), 500

def register_health_route(app):
    @app.route("/health", methods=["GET"])
    def health_check():
        db_connected, _ = check_db_connection()
        pipeline, _ = get_active_pipeline()
        
        status = "ok" if (db_connected and pipeline) else ("partial" if db_connected else "error")
        db_status = "connected" if db_connected else "disconnected"
        model_status = "loaded" if pipeline else "not_trained"
        
        return jsonify({
            "status": status,
            "database": db_status,
            "model": model_status
        }), (200 if status != "error" else 503)

def register_frontend_routes(app):
    # Route for legacy/relative asset links (assets/css/... or assets/js/...)
    @app.route("/assets/<path:filename>")
    def serve_assets(filename):
        return send_from_directory(os.path.join(app.root_path, "static"), filename)

    @app.route("/")
    @app.route("/index.html")
    def index():
        return render_template("index.html")

    @app.route("/login")
    @app.route("/login.html")
    def login_page():
        return render_template("login.html")

    @app.route("/forgot-password")
    @app.route("/forgot-password.html")
    def forgot_password_page():
        return render_template("forgot-password.html")

    @app.route("/<folder>/<filename>")
    def render_role_page(folder, filename):
        if folder in ("admin", "manager", "analyst", "agent", "auditor", "shared"):
            template_path = f"{folder}/{filename}"
            if not template_path.endswith(".html"):
                template_path += ".html"
            try:
                return render_template(template_path)
            except Exception:
                pass
        return render_template("shared/404.html"), 404

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    
    # Configure CORS for local development
    CORS(app, supports_credentials=True, origins=[
        "http://localhost:5500", "http://127.0.0.1:5500",
        "http://localhost:5000", "http://127.0.0.1:5000"
    ])

    # Register components
    register_blueprints(app)
    register_error_handlers(app)
    register_health_route(app)
    register_frontend_routes(app)

    return app
