import os
from dotenv import load_dotenv

load_dotenv()   # reads .env in the project root

class Config:
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_DB = os.getenv('MYSQL_DB', 'bincom_test')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))