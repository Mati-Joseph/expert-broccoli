# server/app.py
from config import Config
from controllers.auth_controller import auth_bp

# Import blueprints
from controllers.user_controller import user_bp
from flasgger import Swagger
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from models import db
from utils.errors import APIError
from utils.limiter import limiter


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Config flask extensions .. jwt here too
    db.init_app(app)
    Migrate(app, db)
    JWTManager(app)
    CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}})
    limiter.init_app(app)

    Swagger(
        app,
        template={
            "info": {
                "title": "Flask MVC API",
                "description": "API documentation for Flask MVC template",
                "version": "1.0.0",
            },
            "securityDefinitions": {
                "Bearer": {
                    "type": "apiKey",
                    "name": "Authorization",
                    "in": "header",
                    "description": "JWT token. Format: Bearer <token>",
                }
            },
        },
    )

    with app.app_context():
        from models import user  # noqa : F401

    # Register blueprints
    app.register_blueprint(user_bp)
    app.register_blueprint(auth_bp)

    #  Central error handlers
    @app.errorhandler(APIError)
    def handle_api_error(e):
        return jsonify({"error": e.message, "status": e.status_code}), e.status_code

    @app.errorhandler(404)
    def handle_404(e):
        return jsonify({"error": "route not found", "status": 404}), 404

    @app.errorhandler(405)
    def handle_405(e):
        return jsonify({"error": "method not allowed", "status": 405}), 405

    @app.errorhandler(500)
    def handle_500(e):
        return jsonify({"error": "internal server error", "status": 500}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5555, debug=True)
