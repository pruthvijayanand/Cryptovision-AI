
import asyncio

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .live_price_service import get_live_crypto_prices


LIVE_COIN_IDS = [
    "bitcoin",
    "ethereum",
    "binancecoin",
    "solana",
    "cardano",
    "ripple",
    "dogecoin",
    "polkadot",
    "avalanche-2",
    "chainlink",
]

PRICE_UPDATE_INTERVAL = 60


class CryptoPriceConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.price_task = None
        self.subscribed_coin_ids = list(LIVE_COIN_IDS)

        await self.accept()

        await self.send_json(
            {
                "type": "connection",
                "status": "connected",
                "message": "CryptoVision AI WebSocket connected.",
            }
        )

        self.price_task = asyncio.create_task(
            self.send_live_prices_periodically()
        )

    async def disconnect(self, close_code):
        if self.price_task is not None:
            self.price_task.cancel()
            self.price_task = None

    async def receive_json(self, content, **kwargs):
        action = content.get("action")

        if action == "ping":
            await self.send_json(
                {
                    "type": "pong",
                    "message": "WebSocket connection is active.",
                }
            )
            return

        if action == "get_prices":
            await self.send_live_prices()
            return

        if action in ("subscribe", "unsubscribe"):
            await self.update_subscription(action, content)
            return

        await self.send_json(
            {
                "type": "error",
                "message": "Unknown WebSocket action.",
            }
        )

    async def update_subscription(self, action, content):
        coins = content.get("coins")

        if not isinstance(coins, list) or not coins:
            await self.send_json(
                {
                    "type": "error",
                    "message": "'coins' must be a non-empty list of coin IDs.",
                }
            )
            return

        if any(
            not isinstance(coin, str) or not coin.strip()
            for coin in coins
        ):
            await self.send_json(
                {
                    "type": "error",
                    "message": "Every coin ID must be a non-empty string.",
                }
            )
            return

        requested_coins = list(
            dict.fromkeys(coin.strip().lower() for coin in coins)
        )

        supported_coins = set(LIVE_COIN_IDS)
        unsupported_coins = [
            coin
            for coin in requested_coins
            if coin not in supported_coins
        ]

        if unsupported_coins:
            await self.send_json(
                {
                    "type": "error",
                    "message": "One or more unsupported cryptocurrency IDs.",
                    "unsupported_coins": unsupported_coins,
                    "supported_coins": LIVE_COIN_IDS,
                }
            )
            return

        if action == "subscribe":
            # Subscribe replaces the current selection.
            self.subscribed_coin_ids = requested_coins

        else:
            # Unsubscribe removes the requested coins.
            self.subscribed_coin_ids = [
                coin
                for coin in self.subscribed_coin_ids
                if coin not in requested_coins
            ]

        await self.send_json(
            {
                "type": "subscription",
                "status": "success",
                "action": action,
                "subscribed_coins": self.subscribed_coin_ids,
            }
        )

        # Immediately send prices for the updated selection.
        await self.send_live_prices()

    async def send_live_prices(self):
        if not self.subscribed_coin_ids:
            await self.send_json(
                {
                    "type": "crypto_prices",
                    "data": {},
                    "message": "No cryptocurrencies are currently subscribed.",
                }
            )
            return

        try:
            result = await sync_to_async(
                get_live_crypto_prices,
                thread_sensitive=False,
            )(self.subscribed_coin_ids.copy())

            if result.get("status") != "success":
                await self.send_json(
                    {
                        "type": "price_error",
                        "message": result.get(
                            "message",
                            "Unable to fetch live cryptocurrency prices.",
                        ),
                    }
                )
                return

            await self.send_json(
                {
                    "type": "crypto_prices",
                    "data": result.get("data", {}),
                    "timestamp": result.get("timestamp"),
                }
            )

        except asyncio.CancelledError:
            raise

        except Exception:
            await self.send_json(
                {
                    "type": "price_error",
                    "message": "Unable to retrieve live cryptocurrency prices.",
                }
            )

    async def send_live_prices_periodically(self):
        while True:
            await self.send_live_prices()
            await asyncio.sleep(PRICE_UPDATE_INTERVAL)
