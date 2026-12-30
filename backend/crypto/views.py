import requests

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics, status, permissions

from .indicators import calculate_indicators
from .prediction import predict_next_price, predict_next_year
from .signals import generate_signal
from .recommendations import generate_recommendation
from .news import fetch_crypto_news
from .sentiment import analyze_news_sentiment
from .services import (
    get_crypto_historical_prices,
    get_crypto_market_risk,
    get_crypto_prediction,
    get_watchlist_summary,
    get_crypto_technical_signal,
)
from .models import Watchlist,PriceAlert
from .serializers import WatchlistSerializer,PriceAlertSerializer
from .models import Notification
from .serializers import NotificationSerializer
from .live_price_service import get_live_crypto_prices
from rest_framework.permissions import IsAuthenticated
from concurrent.futures import ThreadPoolExecutor
from django.core.cache import cache

class CryptoListView(APIView):

    def get(self, request):

        cache_key = "crypto_market_list"
        stale_cache_key = "crypto_market_list_stale"

        # Return recently cached data
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        url = "https://api.coingecko.com/api/v3/coins/markets"

        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 10,
            "page": 1,
            "sparkline": False,
            "price_change_percentage": "24h"
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=15
            )

            response.raise_for_status()

            crypto_data = response.json()

            clean_data = []

            for coin in crypto_data:

                clean_data.append({
                    "id": coin.get("id"),
                    "name": coin.get("name"),
                    "symbol": coin.get("symbol", "").upper(),
                    "image": coin.get("image"),
                    "current_price": coin.get("current_price"),
                    "price_change_24h": coin.get(
                        "price_change_percentage_24h"
                    ),
                    "market_cap": coin.get("market_cap"),
                    "market_cap_rank": coin.get("market_cap_rank"),
                    "total_volume": coin.get("total_volume")
                })

            result = {
                "status": "success",
                "count": len(clean_data),
                "data": clean_data
            }

            # Fresh cache: 2 minutes
            cache.set(cache_key, result, 120)

            # Backup cache: 24 hours
            cache.set(stale_cache_key, result, 86400)

            return Response(result)

        except requests.exceptions.RequestException as error:

            # If CoinGecko fails, use previously saved data
            stale_data = cache.get(stale_cache_key)

            if stale_data:
                return Response(stale_data)

            return Response(
                {
                    "status": "error",
                    "message": "Market data is temporarily unavailable. Please try again later."
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

class CryptoDetailView(APIView):

    def get(self, request, coin_id):

        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"

        params = {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false"
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=10
            )

            if response.status_code == 404:
                return Response(
                    {
                        "status": "error",
                        "message": "Cryptocurrency not found"
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            response.raise_for_status()

            coin = response.json()

            market_data = coin.get("market_data", {})
            current_price = market_data.get("current_price", {})
            price_change = market_data.get(
                "price_change_percentage_24h"
            )

            clean_data = {
                "id": coin.get("id"),

                "name": coin.get("name"),

                "symbol": coin.get(
                    "symbol",
                    ""
                ).upper(),

                "image": coin.get(
                    "image",
                    {}
                ).get("large"),

                "description": coin.get(
                    "description",
                    {}
                ).get("en"),

                "market_cap_rank": coin.get(
                    "market_cap_rank"
                ),

                "current_price": current_price.get("usd"),

                "market_cap": market_data.get(
                    "market_cap",
                    {}
                ).get("usd"),

                "total_volume": market_data.get(
                    "total_volume",
                    {}
                ).get("usd"),

                "price_change_24h": price_change,

                "high_24h": market_data.get(
                    "high_24h",
                    {}
                ).get("usd"),

                "low_24h": market_data.get(
                    "low_24h",
                    {}
                ).get("usd"),

                "circulating_supply": market_data.get(
                    "circulating_supply"
                ),

                "total_supply": market_data.get(
                    "total_supply"
                ),

                "all_time_high": market_data.get(
                    "ath",
                    {}
                ).get("usd"),

                "all_time_low": market_data.get(
                    "atl",
                    {}
                ).get("usd"),
            }

            return Response({
                "status": "success",
                "data": clean_data
            })

        except requests.exceptions.RequestException as error:

            return Response(
                {
                    "status": "error",
                    "message": str(error)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class CryptoChartView(APIView):

    def get(self, request, coin_id):

        days = request.query_params.get("days", "7")

        allowed_days = ["1", "7", "30", "90", "180", "365"]

        if days not in allowed_days:
            return Response(
                {
                    "status": "error",
                    "message": "Invalid days. Use 1, 7, 30, 90, 180, or 365."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"

        params = {
            "vs_currency": "usd",
            "days": days,
            "interval": "daily"
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=10
            )

            if response.status_code == 404:
                return Response(
                    {
                        "status": "error",
                        "message": "Cryptocurrency not found"
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            response.raise_for_status()

            result = response.json()

            prices = []

            for item in result.get("prices", []):
                prices.append({
                    "timestamp": item[0],
                    "price": item[1]
                })

            return Response({
                "status": "success",
                "coin": coin_id,
                "days": int(days),
                "count": len(prices),
                "data": prices
            })

        except requests.exceptions.RequestException as error:

            return Response(
                {
                    "status": "error",
                    "message": str(error)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CryptoIndicatorsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        days = request.query_params.get("days", "30")

        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"

        params = {
            "vs_currency": "usd",
            "days": days,
            "interval": "daily"
        }

        try:

            response = requests.get(
                url,
                params=params,
                timeout=10
            )

            response.raise_for_status()

            result = response.json()

            prices = [
                {
                    "timestamp": item[0],
                    "price": item[1]
                }
                for item in result.get("prices", [])
            ]

            indicators = calculate_indicators(prices)

            return Response({
                "status": "success",
                "coin": coin_id,
                "days": int(days),
                "data": indicators
            })

        except requests.exceptions.RequestException as error:

            return Response(
                {
                    "status": "error",
                    "message": str(error)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CryptoPredictionView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        days = request.query_params.get("days", "365")

        allowed_days = ["30", "90", "180", "365"]

        if days not in allowed_days:
            return Response(
                {
                    "status": "error",
                    "message": "Invalid days value. Use 30, 90, 180, or 365."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        prediction_result = get_crypto_prediction(coin_id, days)

        if prediction_result.get("error"):
            error_message = prediction_result["error"]

            response_status = (
                status.HTTP_400_BAD_REQUEST
                if "Not enough historical data" in error_message
                else status.HTTP_502_BAD_GATEWAY
            )

            return Response(
                {
                    "status": "error",
                    "message": error_message,
                    "details": prediction_result.get("details")
                },
                status=response_status
            )

        return Response(prediction_result)



class CryptoNextYearPredictionView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        days = request.query_params.get("days", "365")

        try:
            days = int(days)
        except (ValueError, TypeError):
            return Response(
                {"error": "days must be a number"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if days < 30 or days > 365:
            return Response(
                {"error": "days must be between 30 and 365"},
                status=status.HTTP_400_BAD_REQUEST
            )

        historical_result = get_crypto_historical_prices(
            coin_id,
            "365"
        )

        if historical_result.get("status") != "success":
            return Response(
                {
                    "status": "error",
                    "message": historical_result.get(
                        "message",
                        "Unable to fetch historical market data"
                    ),
                    "details": historical_result.get("details")
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        prices = historical_result.get("prices", [])

        prediction = predict_next_year(prices, days)

        if "error" in prediction:
            return Response(
                prediction,
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "status": "success",
            "coin": coin_id,
            "prediction_type": "next_year",
            "days": days,
            "data": prediction
        })


class CryptoSignalView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        days = request.query_params.get("days", "30")

        allowed_days = ["30", "90", "180", "365"]

        if days not in allowed_days:
            return Response(
                {
                    "error": "Invalid days value. Use 30, 90, 180, or 365."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        result = get_crypto_technical_signal(coin_id, days)
        print("[SIGNAL VIEW DEBUG] Calling cached technical signal service")

        if result.get("error"):
            return Response(
                result,
                status=status.HTTP_400_BAD_REQUEST
            )

        indicators = result["data"]["indicators"]
        signal = result["data"]

        return Response({
            "status": "success",
            "coin": coin_id,
            "days": int(days),
            "data": {
                "signal": signal["signal"],
                "score": signal["score"],
                "strength": signal["strength"],
                "confidence": signal["confidence"],
                "reasons": signal["reasons"],
                "indicators": {
                    "current_price": round(indicators["current_price"], 2),
                    "sma_7": round(indicators["sma_7"], 2),
                    "ema_7": round(indicators["ema_7"], 2),
                    "rsi": round(indicators["rsi"], 2),
                    "macd": round(indicators["macd"], 2),
                    "signal": round(indicators["signal"], 2)
                }
            }
        })


class CryptoRecommendationView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        days = request.query_params.get("days", "30")

        allowed_days = ["30", "90", "180", "365"]

        if days not in allowed_days:
            return Response(
                {
                    "error": "Invalid days value. Use 30, 90, 180, or 365."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # STEP 1: Get cached ML prediction
        # --------------------------------

        prediction_result = get_crypto_prediction(
            coin_id,
            "365"
        )

        if prediction_result.get("error"):

            error_message = prediction_result.get(
                "error",
                "Unable to generate ML prediction."
            )

            error_status = (
                status.HTTP_400_BAD_REQUEST
                if "not enough" in error_message.lower()
                else status.HTTP_502_BAD_GATEWAY
            )

            return Response(
                {
                    "error": error_message,
                    "details": prediction_result.get("details")
                },
                status=error_status
            )

        prediction = prediction_result["data"]

        # --------------------------------
        # STEP 2: Get cached technical signal
        # --------------------------------

        technical_result = get_crypto_technical_signal(
            coin_id,
            days
        )

        if technical_result.get("error"):

            error_message = technical_result.get(
                "error",
                "Unable to generate technical signal."
            )

            error_status = (
                status.HTTP_400_BAD_REQUEST
                if "not enough" in error_message.lower()
                else status.HTTP_502_BAD_GATEWAY
            )

            return Response(
                {
                    "error": error_message,
                    "details": technical_result.get("details")
                },
                status=error_status
            )

        technical_signal = technical_result["data"]

        # --------------------------------
        # STEP 3: Generate final recommendation
        # --------------------------------

        recommendation = generate_recommendation(
            prediction,
            technical_signal
        )

        # --------------------------------
        # STEP 4: Final API response
        # --------------------------------

        return Response({
            "status": "success",
            "coin": coin_id,
            "days": int(days),
            "data": recommendation
        })


class CryptoSentimentView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        articles_count = request.query_params.get(
            "articles",
            "10"
        )

        try:
            articles_count = int(articles_count)

        except ValueError:

            return Response(
                {
                    "error": "articles must be a number."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if articles_count < 1 or articles_count > 10:

            return Response(
                {
                    "error": (
                        "articles must be between "
                        "1 and 10."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # Create News Query
        # --------------------------------

        query = f"{coin_id} cryptocurrency"

        try:

            # --------------------------------
            # Fetch News
            # --------------------------------

            news_result = fetch_crypto_news(
                query,
                articles_count
            )

            if "error" in news_result:

                return Response(
                    news_result,
                    status=status.HTTP_502_BAD_GATEWAY
                )

            articles = news_result.get(
                "articles",
                []
            )

            if not articles:

                return Response(
                    {
                        "error": (
                            "No cryptocurrency news "
                            "was found."
                        )
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            # --------------------------------
            # Analyze Sentiment
            # --------------------------------

            sentiment_result = (
                analyze_news_sentiment(
                    articles
                )
            )

            # --------------------------------
            # Final Response
            # --------------------------------

            return Response({

                "status": "success",

                "coin": coin_id,

                "articles_requested": articles_count,

                "articles_analyzed": len(articles),

                "data": sentiment_result

            })

        except Exception as e:

            return Response(
                {
                    "error": (
                        "Unable to analyze "
                        "cryptocurrency sentiment."
                    ),
                    "details": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CryptoRiskView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, coin_id):

        days = request.query_params.get("days", "30")

        # STEP 1: Validate requested period before calculations
        allowed_days = ["30", "90", "180", "365"]

        if days not in allowed_days:
            return Response(
                {
                    "error": (
                        "Invalid days value. "
                        "Use 30, 90, 180, or 365."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # STEP 2: Calculate market risk
        risk_result = get_crypto_market_risk(
            coin_id,
            days
        )

        # STEP 3: Handle risk calculation errors
        if risk_result.get("error"):

            error_message = risk_result["error"]

            if (
                "Invalid days value" in error_message
                or "Not enough historical data" in error_message
            ):
                return Response(
                    risk_result,
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(
                risk_result,
                status=status.HTTP_502_BAD_GATEWAY
            )

        # STEP 4: Return successful risk analysis
        return Response(
            risk_result,
            status=status.HTTP_200_OK
        )


class WatchlistListCreateView(generics.ListCreateAPIView):
    serializer_class = WatchlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Watchlist.objects.filter(
            user=self.request.user
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        coin_id = serializer.validated_data["coin_id"]

        if Watchlist.objects.filter(
            user=request.user,
            coin_id=coin_id
        ).exists():
            return Response(
                {
                    "status": "error",
                    "message": (
                        "This coin is already "
                        "in your watchlist."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        watchlist_item = serializer.save(
            user=request.user
        )

        return Response(
            {
                "status": "success",
                "message": "Coin added to watchlist.",
                "data": WatchlistSerializer(
                    watchlist_item
                ).data
            },
            status=status.HTTP_201_CREATED
        )

    def list(self, request, *args, **kwargs):

        # --------------------------------
        # Get Watchlist
        # --------------------------------

        queryset = self.get_queryset()

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        watchlist_data = serializer.data

        coin_ids = [
            item["coin_id"]
            for item in watchlist_data
        ]

        # Handle empty watchlist
        if not watchlist_data:
            return Response(
                {
                    "status": "success",
                    "count": 0,
                    "data": []
                },
                status=status.HTTP_200_OK
            )

        # --------------------------------
        # Fetch Live Market Prices
        # --------------------------------

        live_price_result = get_live_crypto_prices(
            coin_ids
        )

        live_prices = live_price_result.get(
            "data",
            {}
        )

        enriched_watchlist = []

        # --------------------------------
        # Optional Analysis Switch
        # Default: True (backward compatible)
        # --------------------------------

        include_analysis = (
            request.query_params
            .get("include_analysis", "true")
            .lower() == "true"
        )

        # --------------------------------
        # Live Prices Only Mode
        # --------------------------------

        if not include_analysis:

            for item in watchlist_data:

                coin_id = item["coin_id"]

                market_data = live_prices.get(
                    coin_id,
                    {}
                )

                enriched_item = {
                    **item,

                    # Live Market Data
                    "current_price": market_data.get(
                        "current_price"
                    ),

                    "price_change_24h": market_data.get(
                        "price_change_24h"
                    ),

                    "market_cap": market_data.get(
                        "market_cap"
                    ),

                    "market_cap_rank": market_data.get(
                        "market_cap_rank"
                    ),

                    "total_volume": market_data.get(
                        "total_volume"
                    ),

                    # Preserve response structure
                    "risk": {},
                    "prediction": {},
                    "technical_signal": {}
                }

                enriched_watchlist.append(
                    enriched_item
                )

            return Response(
                {
                    "status": "success",
                    "count": len(enriched_watchlist),
                    "data": enriched_watchlist
                },
                status=status.HTTP_200_OK
            )

        # --------------------------------
        # Full Concurrent Analysis
        # --------------------------------

        analysis_tasks = {}

        worker_count = min(
            len(watchlist_data) * 3,
            6
        )

        with ThreadPoolExecutor(
            max_workers=worker_count
        ) as executor:

            # Submit all analysis tasks first
            for item in watchlist_data:

                coin_id = item["coin_id"]

                analysis_tasks[coin_id] = {

                    "risk": executor.submit(
                        get_crypto_market_risk,
                        coin_id,
                        "30"
                    ),

                    "prediction": executor.submit(
                        get_crypto_prediction,
                        coin_id,
                        "365"
                    ),

                    "technical": executor.submit(
                        get_crypto_technical_signal,
                        coin_id,
                        "30"
                    )
                }

            # --------------------------------
            # Collect Results
            # --------------------------------

            for item in watchlist_data:

                coin_id = item["coin_id"]

                tasks = analysis_tasks[coin_id]

                # Live market data
                market_data = live_prices.get(
                    coin_id,
                    {}
                )

                # --------------------------------
                # Risk Analysis
                # --------------------------------

                try:
                    risk_result = tasks["risk"].result()

                except Exception as error:
                    print(
                        f"Watchlist risk error for "
                        f"{coin_id}: {error}"
                    )
                    risk_result = {}

                risk_data = {}

                if risk_result.get("status") == "success":
                    risk_data = risk_result.get(
                        "data",
                        {}
                    )

                # --------------------------------
                # ML Prediction
                # --------------------------------

                try:
                    prediction_result = (
                        tasks["prediction"].result()
                    )

                except Exception as error:
                    print(
                        f"Watchlist prediction error for "
                        f"{coin_id}: {error}"
                    )
                    prediction_result = {}

                prediction_data = {}

                if prediction_result.get("status") == "success":
                    prediction_data = (
                        prediction_result.get(
                            "data",
                            {}
                        )
                    )

                # --------------------------------
                # Technical Signal
                # --------------------------------

                try:
                    technical_signal_result = (
                        tasks["technical"].result()
                    )

                except Exception as error:
                    print(
                        f"Watchlist technical error for "
                        f"{coin_id}: {error}"
                    )
                    technical_signal_result = {}

                technical_signal_data = {}

                if technical_signal_result.get("status") == "success":
                    technical_signal_data = (
                        technical_signal_result.get(
                            "data",
                            {}
                        )
                    )

                # --------------------------------
                # Enriched Watchlist Item
                # --------------------------------

                enriched_item = {
                    **item,

                    # Live Market Data
                    "current_price": market_data.get(
                        "current_price"
                    ),

                    "price_change_24h": market_data.get(
                        "price_change_24h"
                    ),

                    "market_cap": market_data.get(
                        "market_cap"
                    ),

                    "market_cap_rank": market_data.get(
                        "market_cap_rank"
                    ),

                    "total_volume": market_data.get(
                        "total_volume"
                    ),

                    # Risk Analysis
                    "risk": {
                        "risk_score": risk_data.get(
                            "risk_score"
                        ),

                        "risk_level": risk_data.get(
                            "risk_level"
                        ),

                        "volatility": risk_data.get(
                            "volatility"
                        ),

                        "sentiment_score": risk_data.get(
                            "sentiment_score"
                        ),

                        "reasons": risk_data.get(
                            "reasons",
                            []
                        )
                    },

                    # ML Prediction
                    "prediction": {
                        "current_price": prediction_data.get(
                            "current_price"
                        ),

                        "predicted_price": prediction_data.get(
                            "predicted_price"
                        ),

                        "expected_change_percent": prediction_data.get(
                            "expected_change_percent"
                        ),

                        "direction": prediction_data.get(
                            "direction"
                        ),

                        "confidence": prediction_data.get(
                            "confidence"
                        ),

                        "model_performance": prediction_data.get(
                            "model_performance"
                        ),

                        "training_samples": prediction_data.get(
                            "training_samples"
                        ),

                        "test_samples": prediction_data.get(
                            "test_samples"
                        )
                    },

                    # Technical Signal
                    "technical_signal": {
                        "signal": technical_signal_data.get(
                            "signal"
                        ),

                        "score": technical_signal_data.get(
                            "score"
                        ),

                        "strength": technical_signal_data.get(
                            "strength"
                        ),

                        "confidence": technical_signal_data.get(
                            "confidence"
                        ),

                        "reasons": technical_signal_data.get(
                            "reasons",
                            []
                        ),

                        "indicators": technical_signal_data.get(
                            "indicators",
                            {}
                        )
                    }
                }

                enriched_watchlist.append(
                    enriched_item
                )

        # --------------------------------
        # Final Response
        # --------------------------------

        return Response(
            {
                "status": "success",
                "count": len(enriched_watchlist),
                "data": enriched_watchlist
            },
            status=status.HTTP_200_OK
        )

class WatchlistSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        # -----------------------------------------
        # Get user's watchlist
        # -----------------------------------------

        queryset = Watchlist.objects.filter(
            user=request.user
        )

        serializer = WatchlistSerializer(
            queryset,
            many=True
        )

        watchlist_data = serializer.data

        # -----------------------------------------
        # Get coin IDs
        # -----------------------------------------

        coin_ids = [
            item["coin_id"]
            for item in watchlist_data
        ]

        # -----------------------------------------
        # Get live prices
        # -----------------------------------------

        live_price_result = get_live_crypto_prices(
            coin_ids
        )

        live_prices = live_price_result.get(
            "data",
            {}
        )

        enriched_watchlist = []

        # -----------------------------------------
        # Enrich every coin
        # -----------------------------------------

        for item in watchlist_data:

            coin_id = item["coin_id"]

            # Live data
            market_data = live_prices.get(
                coin_id,
                {}
            )

            # Risk
            risk_result = get_crypto_market_risk(
                coin_id,
                "30"
            )

            risk_data = {}

            if risk_result.get("status") == "success":
                risk_data = risk_result.get(
                    "data",
                    {}
                )

            # Prediction
            prediction_result = get_crypto_prediction(
                coin_id,
                "365"
            )

            prediction_data = {}

            if prediction_result.get("status") == "success":
                prediction_data = prediction_result.get(
                    "data",
                    {}
                )

            # -------------------------------------
            # Enriched item
            # -------------------------------------

            enriched_item = {
                **item,

                "current_price": market_data.get(
                    "current_price"
                ),

                "price_change_24h": market_data.get(
                    "price_change_24h"
                ),

                "market_cap": market_data.get(
                    "market_cap"
                ),

                "market_cap_rank": market_data.get(
                    "market_cap_rank"
                ),

                "total_volume": market_data.get(
                    "total_volume"
                ),

                "risk": {
                    "risk_score": risk_data.get(
                        "risk_score"
                    ),

                    "risk_level": risk_data.get(
                        "risk_level"
                    ),

                    "volatility": risk_data.get(
                        "volatility"
                    ),

                    "sentiment_score": risk_data.get(
                        "sentiment_score"
                    ),

                    "reasons": risk_data.get(
                        "reasons",
                        []
                    )
                },

                "prediction": {
                    "current_price": prediction_data.get(
                        "current_price"
                    ),

                    "predicted_price": prediction_data.get(
                        "predicted_price"
                    ),

                    "expected_change_percent": prediction_data.get(
                        "expected_change_percent"
                    ),

                    "direction": prediction_data.get(
                        "direction"
                    ),

                    "confidence": prediction_data.get(
                        "confidence"
                    ),

                    "model_performance": prediction_data.get(
                        "model_performance"
                    ),

                    "training_samples": prediction_data.get(
                        "training_samples"
                    ),

                    "test_samples": prediction_data.get(
                        "test_samples"
                    )
                }
            }

            enriched_watchlist.append(
                enriched_item
            )

        # -----------------------------------------
        # Generate summary
        # -----------------------------------------

        summary = get_watchlist_summary(
            enriched_watchlist
        )

        return Response(summary)

class PriceAlertListCreateView(generics.ListCreateAPIView):
    serializer_class = PriceAlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PriceAlert.objects.filter(
            user=self.request.user
        ).order_by("-created_at")

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        coin_id = serializer.validated_data["coin_id"]
        condition = serializer.validated_data["condition"]
        target_price = serializer.validated_data["target_price"]

        # -----------------------------------------
        # Prevent duplicate active alerts
        # -----------------------------------------

        duplicate_alert = PriceAlert.objects.filter(
            user=request.user,
            coin_id=coin_id,
            condition=condition,
            target_price=target_price,
            is_active=True,
            is_triggered=False
        ).exists()

        if duplicate_alert:
            return Response(
                {
                    "status": "error",
                    "message": (
                        "An active alert with the same "
                        "coin, condition and target price "
                        "already exists."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # -----------------------------------------
        # Create alert
        # -----------------------------------------

        alert = serializer.save(
            user=request.user
        )

        return Response(
            {
                "status": "success",
                "message": "Price alert created successfully.",
                "data": PriceAlertSerializer(alert).data
            },
            status=status.HTTP_201_CREATED
        )

    def list(self, request, *args, **kwargs):

        queryset = self.get_queryset()

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        return Response(
            {
                "status": "success",
                "count": queryset.count(),
                "data": serializer.data
            }
        )

class PriceAlertDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PriceAlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PriceAlert.objects.filter(
            user=self.request.user
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)

        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)

        coin_id = serializer.validated_data.get(
            "coin_id",
            instance.coin_id
        )

        condition = serializer.validated_data.get(
            "condition",
            instance.condition
        )

        target_price = serializer.validated_data.get(
            "target_price",
            instance.target_price
        )

        duplicate_alert = PriceAlert.objects.filter(
            user=request.user,
            coin_id=coin_id,
            condition=condition,
            target_price=target_price,
            is_active=True,
            is_triggered=False
        ).exclude(
            id=instance.id
        ).exists()

        if duplicate_alert:
            return Response(
                {
                    "status": "error",
                    "message": (
                        "Another active alert with the same "
                        "coin, condition and target price "
                        "already exists."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        updated_alert = serializer.save()

        return Response(
            {
                "status": "success",
                "message": "Price alert updated successfully.",
                "data": PriceAlertSerializer(
                    updated_alert
                ).data
            },
            status=status.HTTP_200_OK
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        alert_id = instance.id
        coin_name = instance.coin_name

        self.perform_destroy(instance)

        return Response(
            {
                "status": "success",
                "message": "Price alert deleted successfully.",
                "data": {
                    "alert_id": alert_id,
                    "coin_name": coin_name
                }
            },
            status=status.HTTP_200_OK
        )

class PriceAlertDeleteView(generics.DestroyAPIView):
    serializer_class = PriceAlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PriceAlert.objects.filter(
            user=self.request.user
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        alert_id = instance.id
        coin_name = instance.coin_name

        self.perform_destroy(instance)

        return Response(
            {
                "status": "success",
                "message": "Price alert deleted successfully.",
                "data": {
                    "alert_id": alert_id,
                    "coin_name": coin_name
                }
            },
            status=status.HTTP_200_OK
        )
    

class WatchlistDeleteView(generics.DestroyAPIView):
    serializer_class = WatchlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Watchlist.objects.filter(
            user=self.request.user
        )


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        ).order_by("-created_at")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        unread_count = queryset.filter(
            is_read=False
        ).count()

        return Response({
            "status": "success",
            "count": queryset.count(),
            "unread_count": unread_count,
            "data": serializer.data
        })


class NotificationDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)

        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(
            raise_exception=True
        )

        notification = serializer.save()

        return Response({
            "status": "success",
            "message": "Notification updated successfully.",
            "data": NotificationSerializer(
                notification
            ).data
        })

class LiveCryptoPricesView(APIView):
    """
    Return live cryptocurrency prices.

    Example:
    /api/live-prices/?coins=bitcoin,ethereum
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):

        coins_parameter = request.query_params.get("coins")

        # ----------------------------------------------------
        # Validate query parameter
        # ----------------------------------------------------

        if not coins_parameter:
            return Response(
                {
                    "status": "error",
                    "message": (
                        "Please provide cryptocurrency IDs "
                        "using the 'coins' query parameter."
                    ),
                    "example": (
                        "/api/live-prices/"
                        "?coins=bitcoin,ethereum"
                    ),
                },
                status=400,
            )

        # ----------------------------------------------------
        # Convert comma-separated IDs into a list
        # ----------------------------------------------------

        coin_ids = [
            coin.strip()
            for coin in coins_parameter.split(",")
            if coin.strip()
        ]

        if not coin_ids:
            return Response(
                {
                    "status": "error",
                    "message": (
                        "No valid cryptocurrency IDs provided."
                    ),
                },
                status=400,
            )

        # ----------------------------------------------------
        # Fetch live prices
        # ----------------------------------------------------

        result = get_live_crypto_prices(coin_ids)

        # ----------------------------------------------------
        # Provider failure
        # ----------------------------------------------------

        if result.get("status") == "error":
            return Response(
                result,
                status=503,
            )

        # ----------------------------------------------------
        # Success
        # ----------------------------------------------------

        return Response(
            result,
            status=200,
        )