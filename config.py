import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Use DATABASE_URL env var if set, otherwise default to SQLite
DATABASE_URL = os.environ.get('DATABASE_URL') or                f"sqlite:///{os.path.join(BASE_DIR, 'opportune17a.db')}"

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
