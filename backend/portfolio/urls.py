
from django.urls import path

from .views import (
    PortfolioListCreateView,
    PortfolioDetailView,
    PortfolioHoldingCreateView,
    PortfolioHoldingDeleteView,
    PortfolioSummaryView,
    PortfolioPerformanceHistoryView,
    PortfolioAnalyticsView,
    PortfolioInsightsView,
)


urlpatterns = [
    # Portfolio list and creation
    path(
        "",
        PortfolioListCreateView.as_view(),
        name="portfolio-list-create",
    ),

    # Portfolio details
    path(
        "<int:pk>/",
        PortfolioDetailView.as_view(),
        name="portfolio-detail",
    ),

    # Portfolio holdings
    path(
        "<int:portfolio_id>/holdings/",
        PortfolioHoldingCreateView.as_view(),
        name="portfolio-holding-create",
    ),

    path(
        "<int:portfolio_id>/holdings/<int:pk>/",
        PortfolioHoldingDeleteView.as_view(),
        name="portfolio-holding-delete",
    ),

    # Portfolio summary
    path(
        "<int:portfolio_id>/summary/",
        PortfolioSummaryView.as_view(),
        name="portfolio-summary",
    ),

    # Portfolio performance
    path(
        "<int:portfolio_id>/performance/",
        PortfolioPerformanceHistoryView.as_view(),
        name="portfolio-performance-history",
    ),

    # Portfolio analytics
    path(
        "<int:portfolio_id>/analytics/",
        PortfolioAnalyticsView.as_view(),
        name="portfolio-analytics",
    ),

    # Portfolio insights
    path(
        "<int:portfolio_id>/insights/",
        PortfolioInsightsView.as_view(),
        name="portfolio-insights",
    ),
]
