import webbrowser

from flask import Flask
from config import Config
from routes.main_routes import main_bp
from routes.candidate_routes import candidate_bp
from routes.interviewer_routes import interviewer_bp

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    # Load configuration
    app.config.from_object(Config)
    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(candidate_bp)
    app.register_blueprint(interviewer_bp)
    return app
app = create_app()

if __name__ == "__main__":
    webbrowser.open('http://localhost:5000')
    app.run(debug=True, use_reloader=False)