
from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from unittest.mock import patch

from .models import Watchlist

User = get_user_model()


class WatchlistAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="cryptotest",
            email="cryptotest@example.com",
            password="TestPass123!",
        )

        self.client.force_authenticate(user=self.user)

        self.watchlist_url = reverse("watchlist-list-create")

        self.coin_data = {
            "coin_id": "bitcoin",
            "coin_name": "Bitcoin",
            "symbol": "BTC",
        }

    def test_watchlist_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.watchlist_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_get_empty_watchlist(self):
        response = self.client.get(self.watchlist_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["data"], [])

    def test_add_coin_to_watchlist(self):
        response = self.client.post(
            self.watchlist_url,
            self.coin_data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertTrue(
            Watchlist.objects.filter(
                user=self.user,
                coin_id="bitcoin",
            ).exists()
        )

    def test_duplicate_coin_is_rejected(self):
        Watchlist.objects.create(
            user=self.user,
            **self.coin_data,
        )

        response = self.client.post(
            self.watchlist_url,
            self.coin_data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            Watchlist.objects.filter(
                user=self.user,
                coin_id="bitcoin",
            ).count(),
            1,
        )

    @patch("crypto.views.get_live_crypto_prices")
    def test_get_watchlist_with_live_prices_only(
        self,
        mock_live_prices,
    ):
        Watchlist.objects.create(
            user=self.user,
            **self.coin_data,
        )

        mock_live_prices.return_value = {
            "status": "success",
            "data": {
                "bitcoin": {
                    "current_price": 95000,
                    "price_change_24h": 2.5,
                    "market_cap": 1800000000000,
                    "market_cap_rank": 1,
                    "total_volume": 25000000000,
                }
            },
        }

        response = self.client.get(
            self.watchlist_url,
            {"include_analysis": "false"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

        coin = response.data["data"][0]

        self.assertEqual(coin["coin_id"], "bitcoin")
        self.assertEqual(coin["current_price"], 95000)
        self.assertEqual(coin["risk"], {})
        self.assertEqual(coin["prediction"], {})
        self.assertEqual(coin["technical_signal"], {})

        mock_live_prices.assert_called_once_with(["bitcoin"])

    def test_delete_watchlist_coin(self):
        coin = Watchlist.objects.create(
            user=self.user,
            **self.coin_data,
        )

        delete_url = reverse(
            "watchlist-delete",
            kwargs={"pk": coin.id},
        )

        response = self.client.delete(delete_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertFalse(
            Watchlist.objects.filter(id=coin.id).exists()
        )

    def test_user_cannot_delete_another_users_coin(self):
        another_user = User.objects.create_user(
            username="anotheruser",
            email="anotheruser@example.com",
            password="TestPass123!",
        )

        coin = Watchlist.objects.create(
            user=another_user,
            **self.coin_data,
        )

        delete_url = reverse(
            "watchlist-delete",
            kwargs={"pk": coin.id},
        )

        response = self.client.delete(delete_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertTrue(
            Watchlist.objects.filter(id=coin.id).exists()
        )


class LiveCryptoPricesAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="priceuser",
            email="priceuser@example.com",
            password="TestPass123!",
        )

        self.client.force_authenticate(user=self.user)

        self.live_prices_url = reverse("live-crypto-prices")

    def test_live_prices_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            self.live_prices_url,
            {"coins": "bitcoin"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_live_prices_requires_coins_parameter(self):
        response = self.client.get(self.live_prices_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_live_prices_rejects_empty_coin_list(self):
        response = self.client.get(
            self.live_prices_url,
            {"coins": " , "},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
