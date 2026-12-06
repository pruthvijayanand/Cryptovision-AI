
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Portfolio,
    PortfolioHolding,
    PortfolioPerformance,
)

from .services import create_portfolio_performance_snapshot


User = get_user_model()


# ============================================================
# 1. PORTFOLIO CRUD, OWNERSHIP, HOLDINGS AND HISTORY TESTS
# ============================================================

class PortfolioAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="portfolio_user",
            email="portfolio@example.com",
            password="TestPass123!"
        )

        self.other_user = User.objects.create_user(
            username="other_user",
            email="other@example.com",
            password="TestPass123!"
        )

        self.portfolio = Portfolio.objects.create(
            user=self.user,
            name="My Crypto Portfolio",
            description="Test portfolio"
        )

        self.other_portfolio = Portfolio.objects.create(
            user=self.other_user,
            name="Other Portfolio"
        )

        self.client.force_authenticate(user=self.user)

    def test_create_portfolio(self):
        url = reverse("portfolio-list-create")

        response = self.client.post(
            url,
            {
                "name": "New Portfolio",
                "description": "Created during API test"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Portfolio.objects.filter(
                user=self.user,
                name="New Portfolio"
            ).exists()
        )

    def test_list_only_own_portfolios(self):
        url = reverse("portfolio-list-create")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["name"],
            self.portfolio.name
        )

    def test_retrieve_own_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["name"],
            self.portfolio.name
        )

    def test_cannot_retrieve_other_users_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.other_portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_update_own_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.portfolio.id}
        )

        response = self.client.patch(
            url,
            {"name": "Updated Portfolio"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.portfolio.refresh_from_db()

        self.assertEqual(
            self.portfolio.name,
            "Updated Portfolio"
        )

    def test_cannot_delete_other_users_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.other_portfolio.id}
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertTrue(
            Portfolio.objects.filter(
                id=self.other_portfolio.id
            ).exists()
        )

    def test_delete_own_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.portfolio.id}
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Portfolio.objects.filter(
                id=self.portfolio.id
            ).exists()
        )

    def test_add_holding_to_own_portfolio(self):
        url = reverse(
            "portfolio-holding-create",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.post(
            url,
            {
                "coin_id": "bitcoin",
                "coin_name": "Bitcoin",
                "symbol": "BTC",
                "quantity": "0.50000000",
                "buy_price": "60000.00",
                "buy_date": "2026-12-01"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            PortfolioHolding.objects.filter(
                portfolio=self.portfolio,
                coin_id="bitcoin"
            ).exists()
        )

    def test_cannot_add_holding_to_other_users_portfolio(self):
        url = reverse(
            "portfolio-holding-create",
            kwargs={"portfolio_id": self.other_portfolio.id}
        )

        response = self.client.post(
            url,
            {
                "coin_id": "bitcoin",
                "coin_name": "Bitcoin",
                "symbol": "BTC",
                "quantity": "0.50000000",
                "buy_price": "60000.00",
                "buy_date": "2026-12-01"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertFalse(
            PortfolioHolding.objects.filter(
                portfolio=self.other_portfolio
            ).exists()
        )

    def test_delete_own_holding(self):
        holding = PortfolioHolding.objects.create(
            portfolio=self.portfolio,
            coin_id="bitcoin",
            coin_name="Bitcoin",
            symbol="BTC",
            quantity=Decimal("0.50000000"),
            buy_price=Decimal("60000.00"),
            buy_date="2026-12-01"
        )

        url = reverse(
            "portfolio-holding-delete",
            kwargs={
                "portfolio_id": self.portfolio.id,
                "pk": holding.id
            }
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            PortfolioHolding.objects.filter(
                id=holding.id
            ).exists()
        )

    def test_cannot_delete_other_users_holding(self):
        holding = PortfolioHolding.objects.create(
            portfolio=self.other_portfolio,
            coin_id="ethereum",
            coin_name="Ethereum",
            symbol="ETH",
            quantity=Decimal("1.00000000"),
            buy_price=Decimal("3000.00"),
            buy_date="2026-12-01"
        )

        url = reverse(
            "portfolio-holding-delete",
            kwargs={
                "portfolio_id": self.other_portfolio.id,
                "pk": holding.id
            }
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertTrue(
            PortfolioHolding.objects.filter(
                id=holding.id
            ).exists()
        )

    def test_performance_history_returns_own_portfolio_records(self):
        PortfolioPerformance.objects.create(
            portfolio=self.portfolio,
            total_value=Decimal("75000.00"),
            total_invested=Decimal("60000.00"),
            profit_loss=Decimal("15000.00"),
            profit_loss_percentage=Decimal("25.00")
        )

        PortfolioPerformance.objects.create(
            portfolio=self.other_portfolio,
            total_value=Decimal("50000.00"),
            total_invested=Decimal("45000.00"),
            profit_loss=Decimal("5000.00"),
            profit_loss_percentage=Decimal("11.11")
        )

        url = reverse(
            "portfolio-performance-history",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["data"]), 1)

    def test_performance_history_requires_authentication(self):
        self.client.force_authenticate(user=None)

        url = reverse(
            "portfolio-performance-history",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


# ============================================================
# 2. PORTFOLIO SUMMARY, ANALYTICS AND INSIGHTS TESTS
# ============================================================

class PortfolioSummaryAnalyticsTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="summary_user",
            email="summary@example.com",
            password="TestPass123!"
        )

        self.portfolio = Portfolio.objects.create(
            user=self.user,
            name="Summary Portfolio",
            description="Portfolio testing"
        )

        self.client.force_authenticate(user=self.user)

        self.holding = PortfolioHolding.objects.create(
            portfolio=self.portfolio,
            coin_id="bitcoin",
            coin_name="Bitcoin",
            symbol="BTC",
            quantity=Decimal("0.50000000"),
            buy_price=Decimal("60000.00"),
            buy_date="2026-12-01"
        )

    # --------------------------------------------------------
    # PORTFOLIO SUMMARY
    # --------------------------------------------------------

    @patch("portfolio.views.generate_portfolio_recommendation")
    @patch("portfolio.views.generate_portfolio_insights")
    @patch("portfolio.views.calculate_portfolio_health_score")
    @patch("portfolio.views.calculate_risk_contributors")
    @patch("portfolio.views.rank_asset_risk")
    @patch("portfolio.views.analyze_asset_risk")
    @patch("portfolio.views.calculate_portfolio_risk")
    @patch("portfolio.views.analyze_portfolio_diversification")
    @patch("portfolio.views.analyze_portfolio_concentration")
    @patch("portfolio.views.get_crypto_market_risk")
    @patch("portfolio.views.get_live_crypto_prices")
    def test_portfolio_summary_success(
        self,
        mock_prices,
        mock_market_risk,
        mock_concentration,
        mock_diversification,
        mock_portfolio_risk,
        mock_asset_risk,
        mock_rank,
        mock_contributors,
        mock_health,
        mock_insights,
        mock_recommendation
    ):
        mock_prices.return_value = {
            "status": "success",
            "data": {
                "bitcoin": {
                    "current_price": 70000,
                    "price_change_24h": 2,
                    "market_cap": 1000000,
                    "market_cap_rank": 1,
                    "total_volume": 500000
                }
            }
        }

        mock_market_risk.return_value = {
            "status": "success",
            "data": {"risk_score": 30}
        }

        mock_concentration.return_value = {
            "level": "Low"
        }

        mock_diversification.return_value = {
            "score": 80
        }

        mock_portfolio_risk.return_value = {
            "level": "Moderate"
        }

        mock_asset_risk.return_value = {
            "risk_level": "Low"
        }

        mock_rank.return_value = []
        mock_contributors.return_value = []
        mock_health.return_value = {"score": 80}
        mock_insights.return_value = []
        mock_recommendation.return_value = {
            "recommendation": "HOLD"
        }

        url = reverse(
            "portfolio-summary",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["status"], "success")
        self.assertIn("summary", response.data)
        self.assertIn("holdings", response.data)
        self.assertEqual(len(response.data["holdings"]), 1)

    def test_portfolio_summary_not_found(self):
        url = reverse(
            "portfolio-summary",
            kwargs={"portfolio_id": 99999}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_portfolio_summary_empty_holdings(self):
        self.holding.delete()

        url = reverse(
            "portfolio-summary",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    @patch("portfolio.views.get_live_crypto_prices")
    def test_portfolio_summary_live_price_failure(self, mock_prices):
        mock_prices.return_value = {
            "status": "error",
            "message": "Market service unavailable"
        }

        url = reverse(
            "portfolio-summary",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

    @patch("portfolio.views.get_live_crypto_prices")
    def test_portfolio_summary_missing_coin_price(self, mock_prices):
        mock_prices.return_value = {
            "status": "success",
            "data": {}
        }

        url = reverse(
            "portfolio-summary",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

    # --------------------------------------------------------
    # PORTFOLIO ANALYTICS
    # --------------------------------------------------------

    @patch("portfolio.services.calculate_portfolio_risk_trend")
    @patch("portfolio.services.calculate_portfolio_max_drawdown")
    @patch("portfolio.services.calculate_portfolio_historical_volatility")
    @patch("portfolio.services.calculate_portfolio_health_score")
    @patch("portfolio.services.calculate_portfolio_risk_contributors")
    @patch("portfolio.services.calculate_portfolio_risk")
    @patch("portfolio.services.calculate_portfolio_performance")
    def test_portfolio_analytics_success(
        self,
        mock_performance,
        mock_risk,
        mock_contributors,
        mock_health,
        mock_volatility,
        mock_drawdown,
        mock_trend
    ):
        mock_performance.return_value = {
            "status": "success",
            "total_invested": 60000,
            "total_value": 70000,
            "profit_loss": 10000,
            "profit_loss_percentage": 16.67,
            "holding_breakdown": []
        }

        mock_risk.return_value = {
            "status": "success",
            "data": {"asset_count": 1}
        }

        mock_contributors.return_value = {
            "status": "success",
            "data": {"contributors": []}
        }

        mock_health.return_value = {
            "status": "success",
            "data": {"health_score": 80}
        }

        mock_volatility.return_value = {
            "status": "insufficient_data"
        }

        mock_drawdown.return_value = {
            "status": "insufficient_data"
        }

        mock_trend.return_value = {
            "status": "insufficient_data"
        }

        url = reverse(
            "portfolio-analytics",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["status"], "success")
        self.assertIn("performance", response.data)
        self.assertIn("risk", response.data)

    def test_portfolio_analytics_not_found(self):
        url = reverse(
            "portfolio-analytics",
            kwargs={"portfolio_id": 99999}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    @patch("portfolio.services.calculate_portfolio_performance")
    def test_portfolio_analytics_performance_failure(
        self,
        mock_performance
    ):
        mock_performance.return_value = {
            "status": "error",
            "message": "Portfolio has no holdings."
        }

        url = reverse(
            "portfolio-analytics",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # --------------------------------------------------------
    # PORTFOLIO INSIGHTS
    # --------------------------------------------------------

    @patch("portfolio.views.generate_portfolio_insights")
    def test_portfolio_insights_success(self, mock_insights):
        mock_insights.return_value = {
            "status": "success",
            "portfolio_id": self.portfolio.id,
            "portfolio_name": self.portfolio.name,
            "data": {
                "summary": "Portfolio analysis completed.",
                "insight_count": 0,
                "insights": []
            }
        }

        url = reverse(
            "portfolio-insights",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["status"], "success")

    def test_portfolio_insights_not_found(self):
        url = reverse(
            "portfolio-insights",
            kwargs={"portfolio_id": 99999}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    @patch("portfolio.views.generate_portfolio_insights")
    def test_portfolio_insights_service_failure(self, mock_insights):
        mock_insights.return_value = {
            "status": "error",
            "message": "Unable to calculate portfolio performance."
        }

        url = reverse(
            "portfolio-insights",
            kwargs={"portfolio_id": self.portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


# ============================================================
# 3. PORTFOLIO PERFORMANCE SNAPSHOT SERVICE TESTS
# ============================================================

class PortfolioSnapshotServiceTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="snapshot_user",
            email="snapshot@example.com",
            password="TestPass123!"
        )

        self.portfolio = Portfolio.objects.create(
            user=self.user,
            name="Snapshot Portfolio"
        )

    @patch("portfolio.services.calculate_portfolio_performance")
    def test_create_performance_snapshot_success(self, mock_performance):
        mock_performance.return_value = {
            "status": "success",
            "total_value": 70000,
            "total_invested": 60000,
            "profit_loss": 10000,
            "profit_loss_percentage": 16.67
        }

        result = create_portfolio_performance_snapshot(
            self.portfolio
        )

        self.assertEqual(result["status"], "success")
        self.assertIn("snapshot_id", result)

        self.assertEqual(
            PortfolioPerformance.objects.filter(
                portfolio=self.portfolio
            ).count(),
            1
        )

    @patch("portfolio.services.calculate_portfolio_performance")
    def test_failed_snapshot_does_not_create_record(
        self,
        mock_performance
    ):
        mock_performance.return_value = {
            "status": "error",
            "message": "Portfolio has no holdings."
        }

        result = create_portfolio_performance_snapshot(
            self.portfolio
        )

        self.assertEqual(result["status"], "error")

        self.assertEqual(
            PortfolioPerformance.objects.filter(
                portfolio=self.portfolio
            ).count(),
            0
        )
