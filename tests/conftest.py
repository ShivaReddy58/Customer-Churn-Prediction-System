import pytest
import os
import sys

# Ensure root dir is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app_factory import create_app
from extensions import db
from models_db.role import Role
from models_db.permission import Permission, RolePermission
from models_db.department import Department
from models_db.user import User
from models_db.customer import Customer
from models_db.prediction import Prediction
from models_db.retention_case import RetentionCase
from models_db.system_setting import SystemSetting
from models_db.offer import Offer

@pytest.fixture(scope="session")
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SESSION_COOKIE_SECURE": False
    })
    
    with app.app_context():
        # Ensure tables exist
        db.create_all()
        yield app

@pytest.fixture(scope="function")
def client(app):
    return app.test_client()

@pytest.fixture(scope="function")
def db_session(app):
    with app.app_context():
        yield db.session
