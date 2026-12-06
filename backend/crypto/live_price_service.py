
import json
import time
from threading import Lock

import requests


# ============================================================
# Live price cache and provider configuration
# ============================================================

LIVE_PRICE_CACHE = {}

CACHE_DURATION = 60
COINGECKO_TIMEOUT = (3, 8)

CACHE_LOCK = Lock()

# Prevent duplicate provider requests during simultaneous cache misses.
LIVE_PRICE_REFRESH_LOCK = Lock()

# CoinGecko-first mode for development.
# Set True to enable Binance as the primary provider.
USE_BINANCE = False

BINANCE_RETRY_AFTER = 0
BINANCE_COOLDOWN = 300
BINANCE_STATUS_LOCK = Lock()

BINANCE_TIMEOUT = (1, 2)


# ============================================================
# Binance symbol mapping
# ============================================================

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


# ============================================================
# Binance batch price fetching
# ============================================================

def fetch_binance_prices(coin_ids):
    """
    Fetch multiple cryptocurrency prices using one Binance request.
    """

    global BINANCE_RETRY_AFTER

    if not coin_ids:
        return {}

    # Check whether Binance is temporarily unavailable.
    with BINANCE_STATUS_LOCK:
        if time.time() < BINANCE_RETRY_AFTER:
            print(
                "[LIVE PRICE] Binance skipped: "
                "cooldown active."
            )
            return {}

    symbol_to_coin = {
        BINANCE_SYMBOL_MAP[coin_id]: coin_id
        for coin_id in coin_ids
        if coin_id in BINANCE_SYMBOL_MAP
    }

    if not symbol_to_coin:
        return {}

    symbols = list(symbol_to_coin.keys())

    url = "https://api.binance.com/api/v3/ticker/24hr"

    start_time = time.perf_counter()

    try:
        response = requests.get(
            url,
            params={"symbols": json.dumps(symbols)},
            timeout=BINANCE_TIMEOUT,
        )

        response.raise_for_status()

        ticker_data = response.json()

        result = {}

        for item in ticker_data:

            symbol = item.get("symbol")
            coin_id = symbol_to_coin.get(symbol)

            if not coin_id:
                continue

            result[coin_id] = {
                "current_price": float(item["lastPrice"]),
                "price_change_24h": float(
                    item.get("priceChangePercent", 0)
                ),
                "market_cap": None,
                "market_cap_rank": None,
                "total_volume": float(
                    item.get("quoteVolume", 0)
                ),
                "source": "binance",
            }

        # Reset cooldown after successful HTTP response.
        with BINANCE_STATUS_LOCK:
            BINANCE_RETRY_AFTER = 0

        print(
            f"[LIVE PRICE] Binance batch: "
            f"{time.perf_counter() - start_time:.2f} seconds "
            f"| Coins: {len(result)}"
        )

        return result

    except requests.exceptions.RequestException as error:

        with BINANCE_STATUS_LOCK:
            BINANCE_RETRY_AFTER = (
                time.time() + BINANCE_COOLDOWN
            )

        print(
            f"[LIVE PRICE] Binance unavailable. "
            f"Retry after {BINANCE_COOLDOWN} seconds. "
            f"Error: {error}"
        )

        return {}

    except (ValueError, KeyError, TypeError) as error:

        print(f"[LIVE PRICE] Binance response error: {error}")

        return {}


# ============================================================
# CoinGecko batch price fetching
# ============================================================

def fetch_coingecko_prices(coin_ids):
    """
    Fetch multiple cryptocurrency prices from CoinGecko.
    """

    if not coin_ids:
        return {}

    url = (
        "https://api.coingecko.com/api/v3/"
        "coins/markets"
    )

    params = {
        "vs_currency": "usd",
        "ids": ",".join(coin_ids),
        "order": "market_cap_desc",
        "per_page": len(coin_ids),
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h",
    }

    start_time = time.perf_counter()

    try:
        response = requests.get(
            url,
            params=params,
            timeout=COINGECKO_TIMEOUT,
        )

        response.raise_for_status()

        coins = response.json()

        result = {}

        for coin in coins:

            coin_id = coin.get("id")

            current_price = coin.get("current_price")

            if not coin_id or current_price is None:
                continue

            result[coin_id] = {
                "current_price": current_price,
                "price_change_24h": coin.get(
                    "price_change_percentage_24h"
                ),
                "market_cap": coin.get("market_cap"),
                "market_cap_rank": coin.get("market_cap_rank"),
                "total_volume": coin.get("total_volume"),
                "source": "coingecko",
            }

        print(
            f"[LIVE PRICE] CoinGecko fetch: "
            f"{time.perf_counter() - start_time:.2f} seconds "
            f"| Coins: {len(result)}"
        )

        return result

    except (
        requests.exceptions.RequestException,
        ValueError,
        TypeError,
    ) as error:

        print(f"[LIVE PRICE] CoinGecko error: {error}")

        return {}


# ============================================================
# Main live price function
# ============================================================

def get_live_crypto_prices(coin_ids):
    """
    Get live cryptocurrency prices.

    Strategy:
    1. Check cache.
    2. Acquire refresh lock when cache misses occur.
    3. Check cache again after acquiring the lock.
    4. Use CoinGecko as the primary provider in development.
    5. Optionally use Binance when enabled.
    6. Use stale cached prices if providers fail.
    7. Update cache only with fresh provider data.
    """

    total_start = time.perf_counter()

    if not coin_ids:
        return {
            "status": "error",
            "message": "No cryptocurrency IDs provided.",
        }

    # Remove duplicates while preserving order.
    coin_ids = list(dict.fromkeys(coin_ids))

    result = {}
    fresh_data = {}
    missing_coin_ids = []
    stale_cache = {}

    now = time.time()

    # ========================================================
    # Step 1: Initial cache lookup
    # ========================================================

    cache_start = time.perf_counter()

    with CACHE_LOCK:

        for coin_id in coin_ids:

            cached = LIVE_PRICE_CACHE.get(coin_id)

            if not cached:
                missing_coin_ids.append(coin_id)
                continue

            cache_age = now - cached["timestamp"]

            if cache_age < CACHE_DURATION:

                result[coin_id] = cached["data"]

            else:

                missing_coin_ids.append(coin_id)
                stale_cache[coin_id] = cached["data"]

    print(
        f"[LIVE PRICE] Initial cache lookup: "
        f"{time.perf_counter() - cache_start:.4f} seconds "
        f"| Hits: {len(result)} "
        f"| Misses: {len(missing_coin_ids)}"
    )

    # ========================================================
    # Step 2: Refresh only when cache misses exist
    # ========================================================

    if missing_coin_ids:

        refresh_start = time.perf_counter()

        # Only one request can refresh prices at a time.
        with LIVE_PRICE_REFRESH_LOCK:

            # ------------------------------------------------
            # Step 2A: Recheck cache after acquiring the lock.
            # Another request may have already refreshed it.
            # ------------------------------------------------

            recheck_start = time.perf_counter()

            remaining_coin_ids = []

            now = time.time()

            with CACHE_LOCK:

                for coin_id in missing_coin_ids:

                    cached = LIVE_PRICE_CACHE.get(coin_id)

                    if not cached:
                        remaining_coin_ids.append(coin_id)
                        continue

                    cache_age = now - cached["timestamp"]

                    if cache_age < CACHE_DURATION:

                        result[coin_id] = cached["data"]

                        stale_cache.pop(coin_id, None)

                    else:

                        remaining_coin_ids.append(coin_id)
                        stale_cache[coin_id] = cached["data"]

            print(
                f"[LIVE PRICE] Second cache lookup: "
                f"{time.perf_counter() - recheck_start:.4f} seconds "
                f"| Reused: "
                f"{len(missing_coin_ids) - len(remaining_coin_ids)} "
                f"| Still missing: {len(remaining_coin_ids)}"
            )

            # ------------------------------------------------
            # Step 2B: Optional Binance provider
            # ------------------------------------------------

            if remaining_coin_ids and USE_BINANCE:

                binance_start = time.perf_counter()

                binance_data = fetch_binance_prices(
                    remaining_coin_ids
                )

                result.update(binance_data)
                fresh_data.update(binance_data)

                print(
                    f"[LIVE PRICE] Binance stage: "
                    f"{time.perf_counter() - binance_start:.2f} seconds "
                    f"| Coins: {len(binance_data)}"
                )

            elif remaining_coin_ids:

                print(
                    "[LIVE PRICE] Binance skipped: "
                    "CoinGecko-first development mode enabled."
                )

            # ------------------------------------------------
            # Step 2C: CoinGecko fetch
            # ------------------------------------------------

            remaining_after_binance = [
                coin_id
                for coin_id in remaining_coin_ids
                if coin_id not in result
            ]

            if remaining_after_binance:

                coingecko_start = time.perf_counter()

                fallback_data = fetch_coingecko_prices(
                    remaining_after_binance
                )

                result.update(fallback_data)
                fresh_data.update(fallback_data)

                print(
                    f"[LIVE PRICE] CoinGecko stage: "
                    f"{time.perf_counter() - coingecko_start:.2f} seconds "
                    f"| Coins: {len(fallback_data)}"
                )

            # ------------------------------------------------
            # Step 2D: Update cache with fresh provider data
            # ------------------------------------------------

            cache_update_start = time.perf_counter()

            with CACHE_LOCK:

                for coin_id, data in fresh_data.items():

                    LIVE_PRICE_CACHE[coin_id] = {
                        "timestamp": time.time(),
                        "data": data,
                    }

            print(
                f"[LIVE PRICE] Cache update: "
                f"{time.perf_counter() - cache_update_start:.4f} seconds "
                f"| Fresh coins: {len(fresh_data)}"
            )

        print(
            f"[LIVE PRICE] Refresh lock duration: "
            f"{time.perf_counter() - refresh_start:.2f} seconds"
        )

    # ========================================================
    # Step 3: Stale cache fallback
    # ========================================================

    for coin_id in coin_ids:

        if coin_id in result:
            continue

        if coin_id in stale_cache:

            result[coin_id] = stale_cache[coin_id]

            print(
                f"[LIVE PRICE] Using stale cache: {coin_id}"
            )

    # ========================================================
    # Step 4: Final response
    # ========================================================

    print(
        f"[LIVE PRICE] TOTAL execution: "
        f"{time.perf_counter() - total_start:.2f} seconds "
        f"| Returned coins: {len(result)}/{len(coin_ids)}"
    )

    if not result:

        return {
            "status": "error",
            "message": (
                "Unable to fetch live cryptocurrency prices."
            ),
            "details": (
                "Both Binance and CoinGecko were unavailable."
            ),
        }

    return {
        "status": "success",
        "data": result,
        "timestamp": time.time(),
    }
