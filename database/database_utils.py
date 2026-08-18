import pymysql
from config import Config

def get_raw_connection(with_db=True):
    """Establishes a raw PyMySQL connection for initial schema/database setup."""
    kwargs = {
        "host": Config.DB_HOST,
        "port": int(Config.DB_PORT),
        "user": Config.DB_USER,
        "password": Config.DB_PASSWORD,
        "autocommit": True,
        "cursorclass": pymysql.cursors.DictCursor
    }
    if with_db:
        kwargs["database"] = Config.DB_NAME
    return pymysql.connect(**kwargs)

def execute_sql_file(file_path, with_db=True):
    """Executes multi-statement SQL files line-by-line or statement-by-statement."""
    conn = get_raw_connection(with_db=with_db)
    try:
        with conn.cursor() as cursor:
            with open(file_path, "r", encoding="utf-8") as f:
                sql_content = f.read()
            
            statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]
            for stmt in statements:
                # Remove comment lines before executing
                clean_lines = [line for line in stmt.split("\n") if not line.strip().startswith("--")]
                clean_stmt = "\n".join(clean_lines).strip()
                if not clean_stmt:
                    continue
                cursor.execute(clean_stmt)
    finally:
        conn.close()

def check_db_connection():
    """Checks whether MySQL connection to retainiq_db is alive."""
    try:
        conn = get_raw_connection(with_db=True)
        conn.ping(reconnect=True)
        conn.close()
        return True, "Database connected successfully"
    except Exception as e:
        return False, str(e)
