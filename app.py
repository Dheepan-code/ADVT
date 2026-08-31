import os
from flask import Flask, render_template, session
from config import Config
from database.db import init_db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure required directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'data'), exist_ok=True)

    # Initialize SQLite database schema and seed default admin account
    with app.app_context():
        init_db()

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.personal import personal_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(personal_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.context_processor
    def inject_user_context():
        """Provides user session details globally across all Jinja templates."""
        return {
            'is_logged_in': 'user_id' in session,
            'current_user_name': session.get('name', ''),
            'current_user_email': session.get('email', ''),
            'current_user_role': session.get('role', ''),
            'is_admin': session.get('role') == 'admin'
        }

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('base.html', error_message="Page Not Found (404)"), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('base.html', error_message="Internal Server Error (500)"), 500

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
