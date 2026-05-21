import os

class Config:
    # Flask Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev_key_ai_resume_analyzer_9981')
    
    # Upload Configurations
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    
    # Database Configurations
    # By default, use SQLite if no MySQL connection details are specified in the environment variables
    # Database URL pattern: mysql+mysqlconnector://user:password@host/dbname
    MYSQL_USER = os.environ.get('MYSQL_USER')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'ai_resume_db')
    
    if MYSQL_USER and MYSQL_PASSWORD:
        SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}/{MYSQL_DB}"
    else:
        # Fallback to local SQLite database in workspace
        SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(
            os.path.abspath(os.path.dirname(__file__)), 'ai_resume_analyzer.db'
        )
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
