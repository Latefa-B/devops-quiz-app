import os
import json
import boto3
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()


def get_db_password():
    """Fetch DB password from AWS Secrets Manager using IRSA credentials."""
    secret_name = os.environ.get("DB_SECRET_NAME")

    if not secret_name:
        # Local development — use env var directly
        return os.environ.get("DB_PASSWORD", "postgres")

    try:
        client = boto3.client(
            "secretsmanager",
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
        )
        response = client.get_secret_value(SecretId=secret_name)
        secret = json.loads(response["SecretString"])
        return secret["password"]

    except Exception as e:
        print(f"Warning: could not fetch secret: {e}. Using env var fallback.")
        return os.environ.get("DB_PASSWORD", "postgres")


def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    db_host = os.environ.get("DB_HOST", "localhost")
    db_port = os.environ.get("DB_PORT", "5432")
    db_name = os.environ.get("DB_NAME", "quizdb")
    db_user = os.environ.get("DB_USER", "quizapp")
    db_password = get_db_password()

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so SQLAlchemy knows about all tables
    from app.models import User, Question, Attempt, CategoryScore

    from app.routes import quiz_bp, users_bp, leaderboard_bp

    app.register_blueprint(quiz_bp, url_prefix="/api/quiz")
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(leaderboard_bp, url_prefix="/api/leaderboard")

    return app
