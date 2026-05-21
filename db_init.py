from flask import Flask
from config import Config
from models import db

def init_database():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        try:
            print("Initializing database...")
            db.create_all()
            print("Database initialized successfully!")
        except Exception as e:
            print(f"Error initializing database: {e}")
            print("If you are using MySQL, verify that the MySQL service is running and the database specified in MYSQL_DB exists.")

if __name__ == '__main__':
    init_database()
