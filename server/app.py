# server/app.py
from config import Config
from controllers.auth_controller import auth_bp

# Import blueprints
from controllers.user_controller import user_bp
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from models import db
from utils.errors import APIError
from utils.limiter import limiter  # ← ADD import


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Config flask extensions .. jwt here too
    db.init_app(app)
    Migrate(app, db)
    JWTManager(app)
    CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}})
    limiter.init_app(app)

    # Limiter(
    #     get_remote_address,
    #     app=app,
    #     default_limits=["200 per day", "50 per hour"],
    #     storage_uri="memory://",
    #     #  storage_uri="memory://" stores rate limit counters in memory — fine for
    #     # development. In production you'd switch to Redis:
    #     # storage_uri="redis://localhost:6379".
    # )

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
