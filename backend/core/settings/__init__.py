import os
import sys

# Allow local development without PostgreSQL/Redis
USE_LOCAL_DEV = os.getenv("DJANGO_USE_SQLITE", "false").lower() == "true"

from .base import *

if USE_LOCAL_DEV:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
    CELERY_TASK_ALWAYS_EAGER = True
    CELERY_TASK_EAGER_PROPAGATES = True
    CHROMA_HOST = "localhost"
    CHROMA_PORT = 8000
