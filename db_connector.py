import mariadb  # Your MariaDB connector
import pandas as pd
import os

# db config
# exposed credentials since this is a basic app
DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASS = os.environ.get('DB_PASS', 'admin')
DB_NAME = os.environ.get('DB_NAME', 'bincom_test')

DB_CONFIG = {
    'user': DB_USER,
    'password': DB_PASS,
    'host': DB_HOST,
    'database': DB_NAME,
    'port': 3306
}

def fetch_data_as_df(query, params=None):
    """Executes a SELECT query and returns the results as a pandas DataFrame."""
    conn = None
    try:
        conn = mariadb.connect(**DB_CONFIG)
        df = pd.read_sql(query, conn, params=params)
        return df
    except mariadb.Error as err:
        print(f"Database SELECT Error: {err}")
        return pd.DataFrame()
    finally:
        if conn:
            conn.close()

def execute_query(query, params=None):
    """Executes an INSERT/UPDATE/DELETE query."""
    conn = None
    cursor = None
    try:
        conn = mariadb.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return True
    except mariadb.Error as err:
        print(f"Database EXECUTE Error: {err}")
        if conn:
            conn.rollback()
        return False
    finally:
        # --- FIX ---
        # error removed .is_connected() and check cursor and conn separately
        if cursor:
            cursor.close()
        if conn:
            conn.close()