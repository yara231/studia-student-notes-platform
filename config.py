"""Application configuration.

Everything here is local-first: the app uses a single SQLite file inside the
project folder, so unzipping the project and running ``python run.py`` is enough.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


class Config:
    # Fixed secret so a session survives a server restart during a demo.
    SECRET_KEY = os.environ.get("STUDIA_SECRET_KEY", "studia-local-demo-secret-key")

    DATABASE_PATH = os.path.join(DATA_DIR, "studia.db")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Business rules from SRS NFR7.
    TITLE_MAX = 100
    DESCRIPTION_MAX = 300
    NOTE_MAX = 5000
    URL_MAX = 500
    REJECTION_REASON_MAX = 500

    # Input limits that are not in the SRS but keep the data sane.
    NAME_MAX = 100
    EMAIL_MAX = 150
    PASSWORD_MIN = 8
    SUBJECT_NAME_MAX = 100

    # Werkzeug hashing method. pbkdf2 avoids any OpenSSL/scrypt edge case on
    # a fresh Windows Python install.
    PASSWORD_HASH_METHOD = "pbkdf2:sha256:260000"
