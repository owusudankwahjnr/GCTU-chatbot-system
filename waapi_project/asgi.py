"""
ASGI config for waapi_project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import whatsapp.routing  # or the app where you put routing.py

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'waapi_project.settings')

# Only import Django application after environment is set
django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            whatsapp.routing.websocket_urlpatterns
        )
    ),
})