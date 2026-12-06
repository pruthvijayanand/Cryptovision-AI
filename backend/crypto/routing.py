from django.urls import re_path

from .consumers import CryptoPriceConsumer


websocket_urlpatterns = [
    re_path(
        r"ws/crypto/prices/$",
        CryptoPriceConsumer.as_asgi(),
    ),
]