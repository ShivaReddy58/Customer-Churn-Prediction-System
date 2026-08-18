import os
import sys
import getpass

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.abspath(os.path.join(current_dir, ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from app_factory import create_app
from extensions import db
from models_db.user import User
from models_db.role import Role
from models_db.department import Department

def create_admin_user(email=None, password=None, full_name=None, employee_id=None):
    app = create_app()
    with app.app_context():
        if not email:
            email = input("Admin Email [admin@retainiq.demo]: ").strip() or "admin@retainiq.demo"
        if not full_name:
            full_name = input("Admin Full Name [Super Admin]: ").strip() or "Super Admin"
        if not employee_id:
            employee_id = input("Employee ID [ADMIN-001]: ").strip() or "ADMIN-001"
        if not password:
            password = getpass.getpass("Password [Demo@123]: ") or "Demo@123"

        role = Role.query.filter_by(role_name="SUPER_ADMIN").first()
        if not role:
            print("❌ SUPER_ADMIN role not found. Please run python scripts/init_db.py first.")
            return

        dept = Department.query.filter_by(department_code="ADMIN").first()

        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"Updating password for existing user {email}...")
            existing.set_password(password)
            existing.full_name = full_name
            existing.role_id = role.id
            existing.status = "ACTIVE"
        else:
            print(f"Creating new Super Admin user {email}...")
            user = User(
                employee_id=employee_id,
                email=email,
                full_name=full_name,
                role_id=role.id,
                department_id=dept.id if dept else None,
                status="ACTIVE"
            )
            user.set_password(password)
            db.session.add(user)

        db.session.commit()
        print(f"✅ Super Admin '{email}' configured successfully!")

if __name__ == "__main__":
    create_admin_user()
