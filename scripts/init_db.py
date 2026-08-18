import os
import sys
import pymysql

# Set UTF-8 encoding for stdout on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure workspace root is in sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.abspath(os.path.join(current_dir, ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from config import Config
from database.database_utils import execute_sql_file, get_raw_connection
from scripts.seed_db import seed_database
from app_factory import create_app
from extensions import db

def init_database():
    print("==================================================")
    print("      RetainIQ AI - Database Initialization       ")
    print("==================================================")
    print(f"Connecting to MySQL at {Config.DB_HOST}:{Config.DB_PORT} as '{Config.DB_USER}'...")
    
    try:
        # Step 1: Connect without database and create it
        conn = get_raw_connection(with_db=False)
        with conn.cursor() as cursor:
            print(f"Creating database '{Config.DB_NAME}' if not exists...")
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{Config.DB_NAME}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.close()
        print("[OK] Database created / verified.")
    except Exception as e:
        print(f"[ERROR] Failed to connect to MySQL server: {e}")
        print("\nPlease ensure your local MySQL server is running and credentials in .env are correct.")
        sys.exit(1)
        
    try:
        # Step 2: Execute Schema SQL
        schema_file = os.path.join(root_dir, "database", "schema.sql")
        if os.path.exists(schema_file):
            print("Applying database/schema.sql...")
            execute_sql_file(schema_file, with_db=True)
            print("[OK] database/schema.sql applied.")
            
        app = create_app()
        with app.app_context():
            db.create_all()
            print("[OK] All SQLAlchemy tables verified.")
    except Exception as e:
        print(f"[ERROR] Schema creation error: {e}")
        sys.exit(1)
        
    try:
        # Step 3: Seed essential data
        print("Seeding initial application data and demo users...")
        seed_database()
        print("\n==================================================")
        print("[SUCCESS] Database Initialization Complete!")
        print(f"Database: {Config.DB_NAME}")
        print("You can now start the server with: python app.py")
        print("==================================================")
    except Exception as e:
        print(f"[ERROR] Data seeding error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    init_database()
