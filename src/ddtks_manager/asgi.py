"""ASGI config for ddtks_manager project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ddtks_manager.settings")

application = get_asgi_application()
