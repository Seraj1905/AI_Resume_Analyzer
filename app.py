import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import Config
from models import db, User

# Import Blueprints
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.resume import resume_bp
from routes.interview import interview_bp
from routes.profile import profile_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize Database
    db.init_app(app)
    
    # Initialize Login Manager
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
        
    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(profile_bp)
    
    # Landing Page Route
    @app.route('/')
    def landing():
        return render_template('landing.html')
        
    # Global Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('base.html', error_code=404, error_message="The cyber sector you are searching for does not exist."), 404
        
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('base.html', error_code=500, error_message="An internal mainframe failure occurred."), 500
        
    # Setup Database tables automatically
    with app.app_context():
        try:
            db.create_all()
            print("Database connection verified and tables initialized.")
        except Exception as e:
            print(f"Database initialization warning: {e}")
            
    return app

app = create_app()

if __name__ == '__main__':
    # Run server locally on default port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
