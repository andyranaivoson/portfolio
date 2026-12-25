"""Développement local : SQLite, DEBUG activé, e-mails affichés dans la console."""
from .base import *  # noqa: F401,F403
from .base import BASE_DIR, SECRET_KEY as _SECRET_KEY

DEBUG = True
# Clé de secours utilisable uniquement en local si .env est absent.
SECRET_KEY = _SECRET_KEY or "dev-only-insecure-key-do-not-use-in-production"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Pas de manifeste de fichiers statiques en dev (pas besoin de collectstatic).
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
