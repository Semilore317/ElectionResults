# setup_db.py

import mysql.connector
import subprocess
import sys
from config import Config

SQL_DUMP = 'bincom_test.sql'
DB_CONFIG = {...}  # same as before


def create_db_if_missing():
    conn = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        port=Config.MYSQL_PORT,
    )
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.close()
    conn.close()


def import_dump():
    print(f"Importing {SQL_DUMP} into `{Config.MYSQL_DB}`...")

    cmd = [
        'mariadb',
        '--host=' + Config.MYSQL_HOST,
        '--user=' + Config.MYSQL_USER,
        '--password=' + Config.MYSQL_PASSWORD,
        '--port=' + str(Config.MYSQL_PORT),
        '--default-character-set=utf8mb4',
        '--database=' + Config.MYSQL_DB
    ]

    try:
        with open(SQL_DUMP, 'r', encoding='utf-8') as f:
            result = subprocess.run(
                cmd,
                stdin=f,
                capture_output=True,
                text=True,
                check=True  # ← This will FAIL on any SQL error
            )
        print("SUCCESS: Dump imported!")
    except subprocess.CalledProcessError as e:
        print("FAILED to import dump!")
        print("ERROR OUTPUT:")
        print(e.stderr)
        sys.exit(1)


if __name__ == '__main__':
    create_db_if_missing()
    import_dump()