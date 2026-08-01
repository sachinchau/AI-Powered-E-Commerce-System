import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # Default: SQLite (zero-config). Set DATABASE_URL env var for MySQL.
    # MySQL example: mysql+pymysql://user:password@localhost/ecommerce_db
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'ecommerce.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ML model path
    ML_MODEL_PATH = os.path.join(BASE_DIR, "ml", "size_model.pkl")
