
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Portfolio, PortfolioHolding, PortfolioPerformance


User = get_user_model()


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

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Portfolio.objects.filter(
                user=self.user,
                name="New Portfolio"
            ).exists()
        )

    def test_list_only_own_portfolios(self):
        url = reverse("portfolio-list-create")

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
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

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.portfolio.name)

    def test_cannot_retrieve_other_users_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.other_portfolio.id}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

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

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.portfolio.refresh_from_db()
        self.assertEqual(self.portfolio.name, "Updated Portfolio")

    def test_cannot_delete_other_users_portfolio(self):
        url = reverse(
            "portfolio-detail",
            kwargs={"pk": self.other_portfolio.id}
        )

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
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

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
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

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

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

        self.assertNotEqual(
            response.status_code,
            status.HTTP_201_CREATED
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

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            PortfolioHolding.objects.filter(id=holding.id).exists()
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

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(
            PortfolioHolding.objects.filter(id=holding.id).exists()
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

        self.assertEqual(response.status_code, status.HTTP_200_OK)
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
