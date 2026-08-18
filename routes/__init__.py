from routes.auth_routes import auth_bp
from routes.user_routes import user_bp
from routes.customer_routes import customer_bp
from routes.prediction_routes import prediction_bp
from routes.case_routes import case_bp
from routes.followup_routes import followup_bp
from routes.analyst_routes import analyst_bp
from routes.analytics_routes import analytics_bp
from routes.notification_routes import notification_bp
from routes.report_routes import report_bp
from routes.admin_routes import admin_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(case_bp)
    app.register_blueprint(followup_bp)
    app.register_blueprint(analyst_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(admin_bp)
