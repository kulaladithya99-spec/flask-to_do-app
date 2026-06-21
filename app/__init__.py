from flask import Flask, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os

# Create database object globally
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Use a simpler database path
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "todo.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JSON_SORT_KEYS'] = False

    # Initialize database
    db.init_app(app)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.tasks import task_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(task_bp, url_prefix='/tasks')

    # Root route
    @app.route('/')
    def index():
        """Redirect to dashboard or login based on session"""
        if 'user_id' in session:
            return redirect(url_for('tasks.view_list'))
        return redirect(url_for('auth.login'))

    # Create tables
    with app.app_context():
        db.create_all()

    return app