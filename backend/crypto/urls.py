from django.urls import path

from .views import (
    CryptoListView,
    CryptoDetailView,
    CryptoChartView,
    CryptoIndicatorsView,
    CryptoPredictionView,
    CryptoNextYearPredictionView,
    CryptoSignalView,
    CryptoRecommendationView,
    CryptoSentimentView,
    CryptoRiskView,
    WatchlistListCreateView,
    WatchlistSummaryView,
    WatchlistDeleteView,
    PriceAlertListCreateView,
    PriceAlertDetailView,
    NotificationListView,
    NotificationDetailView,
    LiveCryptoPricesView,
)


urlpatterns = [

    # =====================================================
    # Live Cryptocurrency Prices
    # IMPORTANT:
    # This route MUST come before <str:coin_id>/
    # =====================================================

    path(
        "live-prices/",
        LiveCryptoPricesView.as_view(),
        name="live-crypto-prices",
    ),


    # =====================================================
    # Crypto
    # =====================================================

    path(
        "",
        CryptoListView.as_view(),
        name="crypto-list",
    ),


    # =====================================================
    # Watchlist
    # =====================================================

    path(
        "watchlist/",
        WatchlistListCreateView.as_view(),
        name="watchlist-list-create",
    ),

    path(
        "watchlist/summary/",
        WatchlistSummaryView.as_view(),
        name="watchlist-summary",
    ),

    path(
        "watchlist/<int:pk>/",
        WatchlistDeleteView.as_view(),
        name="watchlist-delete",
    ),


    # =====================================================
    # Price Alerts
    # =====================================================

    path(
        "alerts/",
        PriceAlertListCreateView.as_view(),
        name="price-alert-list-create",
    ),

    path(
        "alerts/<int:pk>/",
        PriceAlertDetailView.as_view(),
        name="price-alert-detail",
    ),


    # =====================================================
    # Notifications
    # =====================================================

    path(
        "notifications/",
        NotificationListView.as_view(),
        name="notification-list",
    ),

    path(
        "notifications/<int:pk>/",
        NotificationDetailView.as_view(),
        name="notification-detail",
    ),


    # =====================================================
    # Crypto-specific endpoints
    # =====================================================

    path(
        "<str:coin_id>/chart/",
        CryptoChartView.as_view(),
        name="crypto-chart",
    ),

    path(
        "<str:coin_id>/indicators/",
        CryptoIndicatorsView.as_view(),
        name="crypto-indicators",
    ),

    path(
        "<str:coin_id>/predict/",
        CryptoPredictionView.as_view(),
        name="crypto-prediction",
    ),

    path(
        "<str:coin_id>/predict-year/",
        CryptoNextYearPredictionView.as_view(),
        name="crypto-next-year-prediction",
    ),

    path(
        "<str:coin_id>/signal/",
        CryptoSignalView.as_view(),
        name="crypto-signal",
    ),

    path(
        "<str:coin_id>/recommendation/",
        CryptoRecommendationView.as_view(),
        name="crypto-recommendation",
    ),

    path(
        "<str:coin_id>/sentiment/",
        CryptoSentimentView.as_view(),
        name="crypto-sentiment",
    ),

    path(
        "<str:coin_id>/risk/",
        CryptoRiskView.as_view(),
        name="crypto-risk",
    ),


    # =====================================================
    # Generic coin detail
    # MUST remain LAST
    # =====================================================

    path(
        "<str:coin_id>/",
        CryptoDetailView.as_view(),
        name="crypto-detail",
    ),
]