
"""
URL configuration for config project.
"""

from django.contrib import admin
from django.urls import include, path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


urlpatterns = [
    # Django Admin
    path("admin/", admin.site.urls),

    # JWT Authentication
    path(
        "api/token/",
        TokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),
    path(
        "api/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
    ),

    # User Authentication and Profile
    path(
        "api/",
        include("users.urls"),
    ),

    # Portfolio URLs
    path(
        "api/portfolio/",
        include("portfolio.urls"),
    ),

    # General Cryptocurrency APIs
    path(
        "api/",
        include("crypto.urls"),
    ),
]
