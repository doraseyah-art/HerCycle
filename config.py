"""Configuration de l'application HerCycle."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Clé secrète utilisée pour signer les sessions.
# En production, définissez la variable d'environnement SECRET_KEY.
SECRET_KEY = os.environ.get("SECRET_KEY", "hercycle-cle-de-developpement-a-changer")

DATABASE = os.path.join(BASE_DIR, "database", "hercycle.db")
SCHEMA = os.path.join(BASE_DIR, "database", "schema.sql")

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 jours
