import requests
import time
from threading import Lock
from .indicators import calculate_indicators
from .news import fetch_crypto_news
from .sentiment import analyze_news_sentiment
from .risk import calculate_risk_score
from .signals import generate_signal
from .prediction import predict_next_price


COIN_NAME_MAP = {
     "bitcoin": "Bitcoin",
     "ethereum": "Ethereum",
     "solana": "Solana",
     "ripple": "Ripple",
     "cardano": "Cardano",
     "dogecoin": "Dogecoin",
     "binancecoin": "BNB",
     "tether": "Tether",
     "usd-coin": "USDC",
     "tron": "TRON",
     "avalanche-2": "Avalanche",
     "chainlink": "Chainlink",
     "polygon": "Polygon"
}

# Simple in-memory cache
LIVE_PRICE_CACHE = {}

# Historical price cache (5 minutes)
HISTORICAL_PRICE_CACHE = {}
HISTORICAL_CACHE_DURATION = 300
HISTORICAL_CACHE_LOCK = Lock()

# Prevent duplicate requests for the same coin and period.
HISTORICAL_CACHE = {}
HISTORICAL_REQUEST_LOCKS = {}
HISTORICAL_REQUEST_LOCKS_GUARD = Lock()

# Technical indicator cache (5 minutes)
INDICATOR_CACHE = {}
INDICATOR_CACHE_DURATION = 300
INDICATOR_CACHE_LOCK = Lock()

RISK_CACHE = {}
RISK_CACHE_DURATION = 300
RISK_CACHE_LOCK = Lock()
RISK_REQUEST_LOCKS = {}
RISK_REQUEST_LOCKS_GUARD = Lock()

# CoinGecko ID -> Binance symbol
BINANCE_SYMBOL_MAP = {
    "bitcoin": "BTCUSDT",
    "ethereum": "ETHUSDT",
    "binancecoin": "BNBUSDT",
    "solana": "SOLUSDT",
    "cardano": "ADAUSDT",
    "ripple": "XRPUSDT",
    "dogecoin": "DOGEUSDT",
    "polkadot": "DOTUSDT",
    "avalanche-2": "AVAXUSDT",
    "chainlink": "LINKUSDT",
}


def get_live_crypto_prices(coin_ids):
    """
    Fetch current cryptocurrency prices.

    Strategy:
    1. Return cached prices if they are less than 60 seconds old.
    2. Try Binance public API for supported coins.
    3. Try CoinGecko for remaining coins.
    4. If APIs fail, use recently cached data.
    """

    if not coin_ids:
        return {
            "status": "error",
            "message": "No cryptocurrency IDs provided.",
        }

    now = time.time()

    result = {}
    missing_coin_ids = []

    # ---------------------------------------------------------
    # STEP 1: CHECK CACHE
    # ---------------------------------------------------------

    for coin_id in coin_ids:

        cached = LIVE_PRICE_CACHE.get(coin_id)

        if cached:
            cache_age = now - cached["timestamp"]

            if cache_age < 60:
                result[coin_id] = cached["data"]
                continue

        missing_coin_ids.append(coin_id)

    # ---------------------------------------------------------
    # STEP 2: BINANCE
    # ---------------------------------------------------------

    for coin_id in missing_coin_ids:

        symbol = BINANCE_SYMBOL_MAP.get(coin_id)

        if not symbol:
            continue

        try:

            url = "https://api.binance.com/api/v3/ticker/24hr"

            response = requests.get(
                url,
                params={
                    "symbol": symbol,
                },
                timeout=10,
            )

            response.raise_for_status()

            data = response.json()

            price = float(data["lastPrice"])

            price_change = float(
                data.get("priceChangePercent", 0)
            )

            crypto_data = {
                "current_price": price,
                "price_change_24h": price_change,
                "market_cap": None,
                "market_cap_rank": None,
                "total_volume": float(
                    data.get("quoteVolume", 0)
                ),
            }

            result[coin_id] = crypto_data

            LIVE_PRICE_CACHE[coin_id] = {
                "timestamp": now,
                "data": crypto_data,
            }

        except requests.exceptions.RequestException:
            continue

        except (KeyError, ValueError, TypeError):
            continue

    # ---------------------------------------------------------
    # STEP 3: COINGECKO FALLBACK
    # ---------------------------------------------------------

    remaining_ids = [
        coin_id
        for coin_id in missing_coin_ids
        if coin_id not in result
    ]

    if remaining_ids:

        try:

            url = (
                "https://api.coingecko.com/api/v3/coins/markets"
            )

            params = {
                "vs_currency": "usd",
                "ids": ",".join(remaining_ids),
                "order": "market_cap_desc",
                "per_page": len(remaining_ids),
                "page": 1,
                "sparkline": "false",
                "price_change_percentage": "24h",
            }

            response = requests.get(
                url,
                params=params,
                timeout=15,
            )

            response.raise_for_status()

            coins = response.json()

            for coin in coins:

                coin_id = coin.get("id")

                if not coin_id:
                    continue

                crypto_data = {
                    "current_price": coin.get(
                        "current_price"
                    ),
                    "price_change_24h": coin.get(
                        "price_change_percentage_24h"
                    ),
                    "market_cap": coin.get(
                        "market_cap"
                    ),
                    "market_cap_rank": coin.get(
                        "market_cap_rank"
                    ),
                    "total_volume": coin.get(
                        "total_volume"
                    ),
                }

                result[coin_id] = crypto_data

                LIVE_PRICE_CACHE[coin_id] = {
                    "timestamp": now,
                    "data": crypto_data,
                }

        except requests.exceptions.RequestException:
            pass

        except (ValueError, TypeError):
            pass

    # ---------------------------------------------------------
    # STEP 4: USE OLD CACHE IF API FAILED
    # ---------------------------------------------------------

    for coin_id in coin_ids:

        if coin_id in result:
            continue

        cached = LIVE_PRICE_CACHE.get(coin_id)

        if cached:

            result[coin_id] = cached["data"]

    # ---------------------------------------------------------
    # STEP 5: FINAL RESULT
    # ---------------------------------------------------------

    if not result:

        return {
            "status": "error",
            "message": "Unable to fetch live cryptocurrency prices.",
            "details": (
                "Both primary and fallback price providers "
                "were unavailable."
            ),
        }

    return {
        "status": "success",
        "data": result,
    }



def get_crypto_historical_prices(coin_id, days="30"):
    """
    Fetch historical prices with caching and per-key request locking.

    Features:
    - Five-minute cache.
    - Prevents duplicate requests for the same coin and period.
    - Allows different coins and periods to fetch independently.
    - Handles CoinGecko HTTP 429 rate limits.
    - Returns stale cached data if the provider fails.
    """

    allowed_days = ["30", "90", "180", "365"]
    days = str(days)

    if days not in allowed_days:
        return {
            "status": "error",
            "message": "Invalid days value.",
            "allowed_days": allowed_days
        }

    cache_key = (coin_id, days)

    # --------------------------------------------------------
    # STEP 1: Get a dedicated lock for this coin and period.
    # --------------------------------------------------------

    with HISTORICAL_REQUEST_LOCKS_GUARD:
        request_lock = HISTORICAL_REQUEST_LOCKS.setdefault(
            cache_key,
            Lock()
        )

    # Only requests for the same coin and period wait together.
    with request_lock:

        # ----------------------------------------------------
        # STEP 2: Check cache again after acquiring the lock.
        # ----------------------------------------------------

        now = time.time()

        with HISTORICAL_CACHE_LOCK:
            cached = HISTORICAL_PRICE_CACHE.get(cache_key)

            if (
                cached
                and now - cached["timestamp"] < HISTORICAL_CACHE_DURATION
            ):
                cached_result = cached["data"].copy()
                cached_result["prices"] = [
                    item.copy()
                    for item in cached["data"]["prices"]
                ]

                print(
                    f"[HISTORY CACHE] HIT: {coin_id} | "
                    f"Days: {days} | "
                    f"Age: {now - cached['timestamp']:.2f}s"
                )

                return cached_result

        print(
            f"[HISTORY CACHE] MISS: {coin_id} | "
            f"Days: {days} | Fetching from CoinGecko"
        )

        # ----------------------------------------------------
        # STEP 3: Fetch historical data.
        # ----------------------------------------------------

        chart_url = (
            f"https://api.coingecko.com/api/v3/"
            f"coins/{coin_id}/market_chart"
        )

        params = {
            "vs_currency": "usd",
            "days": days,
            "interval": "daily"
        }

        try:
            response = requests.get(
                chart_url,
                params=params,
                timeout=15
            )

            response.raise_for_status()
            chart_data = response.json()

        except requests.exceptions.HTTPError as e:

            status_code = (
                e.response.status_code
                if e.response is not None
                else None
            )

            if status_code == 429:
                retry_after = (
                    e.response.headers.get("Retry-After")
                    if e.response is not None
                    else None
                )

                print(
                    f"[HISTORY CACHE] RATE LIMITED: {coin_id} | "
                    f"Days: {days} | "
                    f"Retry-After: {retry_after}"
                )

            else:
                print(
                    f"[HISTORY CACHE] HTTP ERROR: {coin_id} | "
                    f"Status: {status_code} | {str(e)}"
                )

            # Return stale cached data if available.
            with HISTORICAL_CACHE_LOCK:
                stale = HISTORICAL_PRICE_CACHE.get(cache_key)

                if stale:
                    stale_result = stale["data"].copy()
                    stale_result["prices"] = [
                        item.copy()
                        for item in stale["data"]["prices"]
                    ]
                    stale_result["cache_stale"] = True

                    print(
                        f"[HISTORY CACHE] STALE DATA USED: "
                        f"{coin_id} | Days: {days}"
                    )

                    return stale_result

            return {
                "status": "error",
                "message": (
                    "CoinGecko rate limit exceeded."
                    if status_code == 429
                    else "Unable to fetch historical cryptocurrency data."
                ),
                "details": str(e)
            }

        except requests.exceptions.RequestException as e:

            print(
                f"[HISTORY CACHE] API ERROR: {coin_id} | {str(e)}"
            )

            with HISTORICAL_CACHE_LOCK:
                stale = HISTORICAL_PRICE_CACHE.get(cache_key)

                if stale:
                    stale_result = stale["data"].copy()
                    stale_result["prices"] = [
                        item.copy()
                        for item in stale["data"]["prices"]
                    ]
                    stale_result["cache_stale"] = True

                    print(
                        f"[HISTORY CACHE] STALE DATA USED: "
                        f"{coin_id} | Days: {days}"
                    )

                    return stale_result

            return {
                "status": "error",
                "message": (
                    "Unable to fetch historical cryptocurrency data."
                ),
                "details": str(e)
            }

        except ValueError as e:

            print(
                f"[HISTORY CACHE] JSON ERROR: {coin_id} | {str(e)}"
            )

            return {
                "status": "error",
                "message": "Invalid response from CoinGecko.",
                "details": str(e)
            }

        # ----------------------------------------------------
        # STEP 4: Validate historical price data.
        # ----------------------------------------------------

        raw_prices = chart_data.get("prices", [])

        if not raw_prices:
            return {
                "status": "error",
                "message": (
                    "CoinGecko returned no historical price data."
                )
            }

        prices = []

        for item in raw_prices:

            if not isinstance(item, list) or len(item) < 2:
                continue

            try:
                timestamp = item[0]
                price = float(item[1])

                if price <= 0:
                    continue

                prices.append({
                    "timestamp": timestamp,
                    "price": price
                })

            except (TypeError, ValueError):
                continue

        if not prices:
            return {
                "status": "error",
                "message": "No valid historical prices were found."
            }

        # ----------------------------------------------------
        # STEP 5: Build the existing API response structure.
        # ----------------------------------------------------

        result = {
            "status": "success",
            "coin": coin_id,
            "days": int(days),
            "prices": prices,
            "price_points": len(prices)
        }

        # ----------------------------------------------------
        # STEP 6: Save successful response in cache.
        # ----------------------------------------------------

        with HISTORICAL_CACHE_LOCK:
            HISTORICAL_PRICE_CACHE[cache_key] = {
                "timestamp": time.time(),
                "data": result
            }

        print(
            f"[HISTORY CACHE] STORED: {coin_id} | "
            f"Days: {days} | "
            f"Price points: {len(prices)}"
        )

        return result



def get_crypto_technical_signal(coin_id, days="30"):
    """Generate a technical trading signal using cached indicators."""

    print(
    f"[INDICATOR DEBUG] Function called: "
    f"{coin_id} | Days: {days}"
    )

    days = str(days)
    cache_key = (coin_id, days)
    now = time.time()

    # STEP 1: Check indicator cache
    with INDICATOR_CACHE_LOCK:
        print("[INDICATOR DEBUG] Reached indicator cache section")
        cached = INDICATOR_CACHE.get(cache_key)

        if (
            cached
            and now - cached["timestamp"] < INDICATOR_CACHE_DURATION
        ):
            print(
                f"[INDICATOR CACHE] HIT: {coin_id} | Days: {days}"
            )

            indicators = cached["data"].copy()

        else:
            indicators = None

    # STEP 2: Calculate indicators if cache is unavailable
    if indicators is None:

        historical_result = get_crypto_historical_prices(
            coin_id, days
        )

        if historical_result.get("status") != "success":
            return {
                "error": historical_result.get(
                    "message", "Unable to fetch historical data."
                ),
                "details": historical_result.get("details")
            }

        prices = historical_result.get("prices", [])

        if len(prices) < 20:
            return {"error": "Not enough historical data."}

        print(
            f"[INDICATOR CACHE] MISS: {coin_id} | Days: {days}"
        )

        indicators = calculate_indicators(prices)

        if "error" in indicators:
            return indicators

        # STEP 3: Store calculated indicators
        with INDICATOR_CACHE_LOCK:
            INDICATOR_CACHE[cache_key] = {
                "timestamp": time.time(),
                "data": indicators.copy()
            }

    # STEP 4: Generate signal
    signal_result = generate_signal(indicators)

    return {
        "status": "success",
        "coin": coin_id,
        "days": int(days),
        "data": {
            **signal_result,
            "indicators": indicators
        }
    }

def get_crypto_prediction(coin_id, days="365"):
    """Generate the next-day ML prediction using cached historical prices."""

    days = str(days)
    historical_result = get_crypto_historical_prices(coin_id, days)

    if historical_result.get("status") != "success":
        return {
            "error": historical_result.get(
                "message", "Unable to fetch historical data."
            ),
            "details": historical_result.get("details")
        }

    prices = historical_result.get("prices", [])
    if len(prices) < 50:
        return {
            "error": "Not enough historical data for prediction.",
            "price_points": len(prices)
        }

    prediction_result = predict_next_price(prices)
    if "error" in prediction_result:
        return prediction_result

    return {
        "status": "success",
        "coin": coin_id,
        "days": int(days),
        "data": prediction_result
    }

def get_crypto_signal(coin_id, days="30"):
    """
    Calculate technical trading signal
    for a cryptocurrency.
    """

    allowed_days = [
        "30",
        "90",
        "180",
        "365"
    ]

    if days not in allowed_days:
        return {
            "error": "Invalid days value.",
            "allowed_days": allowed_days
        }

    chart_url = (
        f"https://api.coingecko.com/api/v3/"
        f"coins/{coin_id}/market_chart"
    )

    params = {
        "vs_currency": "usd",
        "days": days,
        "interval": "daily"
    }

    try:
        response = requests.get(
            chart_url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        chart_data = response.json()

    except requests.exceptions.RequestException as e:
        return {
            "error": "Unable to fetch historical data.",
            "details": str(e)
        }

    prices = [
        {
            "timestamp": item[0],
            "price": item[1]
        }
        for item in chart_data.get(
            "prices",
            []
        )
    ]

    if len(prices) < 20:
        return {
            "error": "Not enough historical data."
        }

    indicators = calculate_indicators(
        prices
    )

    if "error" in indicators:
        return indicators

    signal = generate_signal(
        indicators
    )

    return {
        "status": "success",
        "coin": coin_id,
        "days": int(days),
        "data": {
            "signal": signal,
            "indicators": indicators
        }
    }

def get_watchlist_summary(watchlist_items):
    """
    Generate an overall summary for a user's watchlist.

    watchlist_items should contain enriched watchlist data
    including prediction and risk information.
    """

    if not watchlist_items:
        return {
            "status": "success",
            "message": "Watchlist is empty.",
            "data": {
                "total_coins": 0,
                "bullish_coins": 0,
                "bearish_coins": 0,
                "neutral_coins": 0,
                "low_risk_coins": 0,
                "moderate_risk_coins": 0,
                "high_risk_coins": 0,
                "extreme_risk_coins": 0,
                "average_confidence": 0,
                "watchlist_outlook": "No Data",
                "top_opportunity": None,
                "highest_risk_coin": None,
            }
        }

    total_coins = len(watchlist_items)

    bullish_coins = 0
    bearish_coins = 0
    neutral_coins = 0

    low_risk_coins = 0
    moderate_risk_coins = 0
    high_risk_coins = 0
    extreme_risk_coins = 0

    confidence_scores = []

    opportunity_candidates = []
    risk_candidates = []

    for item in watchlist_items:

        # -----------------------------------------
        # Prediction information
        # -----------------------------------------

        prediction = item.get("prediction", {})

        direction = prediction.get("direction")

        confidence = prediction.get(
            "confidence",
            {}
        )

        confidence_score = confidence.get(
            "score"
        )

        expected_change = prediction.get(
            "expected_change_percent"
        )

        # Count market direction
        if direction == "Bullish":
            bullish_coins += 1

        elif direction == "Bearish":
            bearish_coins += 1

        else:
            neutral_coins += 1

        # Store valid confidence scores
        if confidence_score is not None:
            try:
                confidence_scores.append(
                    float(confidence_score)
                )
            except (TypeError, ValueError):
                pass

        # -----------------------------------------
        # Risk information
        # -----------------------------------------

        risk = item.get("risk", {})

        risk_level = risk.get(
            "risk_level"
        )

        risk_score = risk.get(
            "risk_score"
        )

        if risk_level == "Low":
            low_risk_coins += 1

        elif risk_level == "Moderate":
            moderate_risk_coins += 1

        elif risk_level == "High":
            high_risk_coins += 1

        elif risk_level == "Extreme":
            extreme_risk_coins += 1

        # -----------------------------------------
        # Opportunity candidates
        # -----------------------------------------

        if (
            direction == "Bullish"
            and expected_change is not None
        ):
            try:
                opportunity_candidates.append(
                    {
                        "coin_id": item.get("coin_id"),
                        "coin_name": item.get("coin_name"),
                        "symbol": item.get("symbol"),
                        "expected_change_percent": float(
                            expected_change
                        ),
                        "confidence": float(
                            confidence_score
                        ) if confidence_score is not None else 0
                    }
                )
            except (TypeError, ValueError):
                pass

        # -----------------------------------------
        # Risk candidates
        # -----------------------------------------

        if risk_score is not None:
            try:
                risk_candidates.append(
                    {
                        "coin_id": item.get("coin_id"),
                        "coin_name": item.get("coin_name"),
                        "symbol": item.get("symbol"),
                        "risk_score": float(
                            risk_score
                        ),
                        "risk_level": risk_level
                    }
                )
            except (TypeError, ValueError):
                pass

    # -----------------------------------------
    # Average confidence
    # -----------------------------------------

    if confidence_scores:
        average_confidence = round(
            sum(confidence_scores)
            / len(confidence_scores),
            2
        )
    else:
        average_confidence = 0

    # -----------------------------------------
    # Overall watchlist outlook
    # -----------------------------------------

    if bullish_coins > bearish_coins:
        watchlist_outlook = "Bullish"

    elif bearish_coins > bullish_coins:
        watchlist_outlook = "Bearish"

    elif bullish_coins == bearish_coins:
        watchlist_outlook = "Mixed"

    else:
        watchlist_outlook = "Neutral"

    # -----------------------------------------
    # Top opportunity
    # -----------------------------------------

    top_opportunity = None

    if opportunity_candidates:
        top_opportunity = max(
            opportunity_candidates,
            key=lambda item: (
                item["expected_change_percent"],
                item["confidence"]
            )
        )

    # -----------------------------------------
    # Highest risk coin
    # -----------------------------------------

    highest_risk_coin = None

    if risk_candidates:
        highest_risk_coin = max(
            risk_candidates,
            key=lambda item: item["risk_score"]
        )

    # -----------------------------------------
    # Final summary
    # -----------------------------------------

    return {
        "status": "success",
        "data": {
            "total_coins": total_coins,

            "bullish_coins": bullish_coins,
            "bearish_coins": bearish_coins,
            "neutral_coins": neutral_coins,

            "low_risk_coins": low_risk_coins,
            "moderate_risk_coins": moderate_risk_coins,
            "high_risk_coins": high_risk_coins,
            "extreme_risk_coins": extreme_risk_coins,

            "average_confidence": average_confidence,

            "watchlist_outlook": watchlist_outlook,

            "top_opportunity": top_opportunity,

            "highest_risk_coin": highest_risk_coin
        }
    }


def get_crypto_technical_signal(coin_id, days="30"):
    """Generate a technical trading signal using cached indicators."""

    days = str(days)
    cache_key = (coin_id, days)
    now = time.time()

    print(
        f"[INDICATOR DEBUG] Function called: "
        f"{coin_id} | Days: {days}"
    )

    # STEP 1: Check indicator cache
    with INDICATOR_CACHE_LOCK:

        print("[INDICATOR DEBUG] Reached indicator cache section")

        cached = INDICATOR_CACHE.get(cache_key)

        if (
            cached
            and now - cached["timestamp"] < INDICATOR_CACHE_DURATION
        ):
            print(
                f"[INDICATOR CACHE] HIT: {coin_id} | Days: {days}"
            )

            indicators = cached["data"].copy()

        else:
            indicators = None

    # STEP 2: Calculate indicators if cache is unavailable
    if indicators is None:

        historical_result = get_crypto_historical_prices(
            coin_id, days
        )

        if historical_result.get("status") != "success":
            return {
                "error": historical_result.get(
                    "message", "Unable to fetch historical data."
                ),
                "details": historical_result.get("details")
            }

        prices = historical_result.get("prices", [])

        if len(prices) < 20:
            return {"error": "Not enough historical data."}

        print(
            f"[INDICATOR CACHE] MISS: {coin_id} | Days: {days}"
        )

        indicators = calculate_indicators(prices)

        if "error" in indicators:
            return indicators

        # STEP 3: Store calculated indicators
        with INDICATOR_CACHE_LOCK:
            INDICATOR_CACHE[cache_key] = {
                "timestamp": time.time(),
                "data": indicators.copy()
            }

    # STEP 4: Generate signal
    signal_result = generate_signal(indicators)

    return {
        "status": "success",
        "coin": coin_id,
        "days": int(days),
        "data": {
            **signal_result,
            "indicators": indicators
        }
    }


def get_current_price_for_alert(coin_id):
    result = get_live_crypto_prices([coin_id])

    if result.get("status") != "success":
        return {
            "status": "error",
            "message": "Unable to fetch current crypto price.",
            "details": result.get("details")
        }

    coin_data = result.get("data", {}).get(coin_id)

    if not coin_data:
        return {
            "status": "error",
            "message": "Cryptocurrency price not found."
        }

    current_price = coin_data.get("current_price")

    if current_price is None:
        return {
            "status": "error",
            "message": "Current price is unavailable."
        }

    return {
        "status": "success",
        "coin_id": coin_id,
        "current_price": current_price,
        "price_change_24h": coin_data.get(
            "price_change_24h"
        ),
        "market_cap": coin_data.get(
            "market_cap"
        ),
        "market_cap_rank": coin_data.get(
            "market_cap_rank"
        ),
        "total_volume": coin_data.get(
            "total_volume"
        )
    }



def get_crypto_market_risk(coin_id, days="30"):
    """
    Calculate cryptocurrency market risk using historical
    price volatility and news sentiment.

    Results are cached for five minutes per coin and period.
    """

    allowed_days = ["30", "90", "180", "365"]
    days = str(days)

    if days not in allowed_days:
        return {
            "error": (
                "Invalid days value. "
                "Use 30, 90, 180, or 365."
            )
        }

    days_int = int(days)
    cache_key = (coin_id, days)

    # STEP 1: Check existing cache
    with RISK_CACHE_LOCK:
        cached_result = RISK_CACHE.get(cache_key)

        if cached_result:
            cached_time, cached_data = cached_result

            if time.time() - cached_time < RISK_CACHE_DURATION:
                print(
                    f"[RISK CACHE] HIT: {coin_id} ({days} days)"
                )
                return cached_data.copy()

            RISK_CACHE.pop(cache_key, None)

    # STEP 2: Get or create a per-key lock
    with RISK_REQUEST_LOCKS_GUARD:
        request_lock = RISK_REQUEST_LOCKS.setdefault(
            cache_key, Lock()
        )

    with request_lock:

        # STEP 3: Recheck cache after acquiring lock
        with RISK_CACHE_LOCK:
            cached_result = RISK_CACHE.get(cache_key)

            if cached_result:
                cached_time, cached_data = cached_result

                if time.time() - cached_time < RISK_CACHE_DURATION:
                    print(
                        f"[RISK CACHE] HIT AFTER WAIT: "
                        f"{coin_id} ({days} days)"
                    )
                    return cached_data.copy()

                RISK_CACHE.pop(cache_key, None)

        try:
            # STEP 4: Historical price retrieval
            historical_start = time.perf_counter()

            historical_result = get_crypto_historical_prices(
                coin_id, days
            )

            historical_time = time.perf_counter() - historical_start

            print(
                f"[RISK PERF] {coin_id} Historical prices: "
                f"{historical_time:.4f}s"
            )

            if historical_result.get("status") != "success":
                return {
                    "error": historical_result.get(
                        "message",
                        "Unable to fetch historical cryptocurrency data."
                    ),
                    "details": historical_result.get("details")
                }

            prices = [
                item["price"]
                for item in historical_result.get("prices", [])
            ]

            if len(prices) < 20:
                return {
                    "error": "Not enough historical data."
                }

            # STEP 5: Volatility calculation
            import numpy as np

            price_array = np.array(prices, dtype=float)

            returns = np.diff(price_array) / price_array[:-1]
            volatility = float(np.std(returns) * 100)

            if volatility < 2:
                volatility_score = 20
            elif volatility < 4:
                volatility_score = 40
            elif volatility < 6:
                volatility_score = 60
            elif volatility < 10:
                volatility_score = 80
            else:
                volatility_score = 95

            # STEP 6: News and sentiment analysis
            sentiment_score = 0.0
            news_start = time.perf_counter()

            try:
                news_result = fetch_crypto_news(
                    f"{coin_id} cryptocurrency", 10
                )

                news_time = time.perf_counter() - news_start
                articles = news_result.get("articles", [])

                print(
                    f"[RISK PERF] {coin_id} News fetching: "
                    f"{news_time:.4f}s | Articles: {len(articles)}"
                )

                sentiment_start = time.perf_counter()

                if articles:
                    sentiment_result = analyze_news_sentiment(
                        articles
                    )

                    sentiment_score = float(
                        sentiment_result.get("sentiment_score", 0)
                    )

                sentiment_time = time.perf_counter() - sentiment_start

                print(
                    f"[RISK PERF] {coin_id} Sentiment analysis: "
                    f"{sentiment_time:.4f}s"
                )

            except Exception as e:
                print(
                    f"[RISK PERF] {coin_id} "
                    f"News/sentiment error: {e}"
                )
                sentiment_score = 0.0

            # STEP 7: Final risk score
            sentiment_risk = abs(sentiment_score) * 20

            risk_score = (
                volatility_score * 0.8
                + sentiment_risk * 0.2
            )

            risk_score = min(
                100, max(0, round(risk_score, 2))
            )

            # STEP 8: Risk classification
            if risk_score < 35:
                risk_level = "Low"
            elif risk_score < 65:
                risk_level = "Moderate"
            else:
                risk_level = "High"

            # STEP 9: Risk reasons
            reasons = [
                f"Historical volatility: {round(volatility, 2)}%"
            ]

            if volatility >= 6:
                reasons.append("High price volatility detected.")
            elif volatility >= 4:
                reasons.append("Moderate price volatility detected.")
            else:
                reasons.append("Relatively lower price volatility.")

            if sentiment_score > 0.2:
                reasons.append("Positive market sentiment.")
            elif sentiment_score < -0.2:
                reasons.append("Negative market sentiment.")
            else:
                reasons.append(
                    "Market sentiment is relatively neutral."
                )

            # STEP 10: Preserve original response structure
            result = {
                "status": "success",
                "coin": coin_id,
                "days": days_int,
                "data": {
                    "risk_score": risk_score,
                    "risk_level": risk_level,
                    "volatility": round(volatility, 2),
                    "sentiment_score": round(sentiment_score, 4),
                    "reasons": reasons,
                }
            }

            print(
                f"[RISK PERF] {coin_id} "
                f"Final risk score: {risk_score} "
                f"| Level: {risk_level}"
            )

            # STEP 11: Store successful result
            with RISK_CACHE_LOCK:
                RISK_CACHE[cache_key] = (
                    time.time(), result.copy()
                )

            print(
                f"[RISK CACHE] STORED: {coin_id} ({days} days)"
            )

            return result

        except requests.exceptions.RequestException as e:
            return {
                "error": (
                    "Unable to fetch historical "
                    "cryptocurrency data."
                ),
                "details": str(e),
            }

        except Exception as e:
            return {
                "error": (
                    "Unable to calculate "
                    "cryptocurrency market risk."
                ),
                "details": str(e),
            }
