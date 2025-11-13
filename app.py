# app.py

from flask import Flask, g
import mysql.connector
from config import Config
from routes import init_routes

app = Flask(__name__)

def get_db():
    if 'db' not in g:
        g.db = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB,
            port=Config.MYSQL_PORT,
            autocommit=True,
            charset='utf8mb4'
        )
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# Attach to app
app.get_db = get_db

init_routes(app)

if __name__ == '__main__':
    app.run(debug=True)