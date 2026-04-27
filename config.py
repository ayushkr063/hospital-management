# ============================================================
#  config.py – Application & Database Configuration
# ============================================================

class Config:
    # Flask secret key (change in production)
    SECRET_KEY = "hospital_secret_key_2025"

    # ── MySQL connection settings ─────────────────────────────
    DB_HOST     = "localhost"
    DB_PORT     =3306
    DB_USER     = "root"         # change to your MySQL username
    DB_PASSWORD = "Akyu@6069s" # change to your MySQL password
    DB_NAME     = "hospital_db"
