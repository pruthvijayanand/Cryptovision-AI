
import os
import re
import time
from threading import Lock

import requests
from dotenv import load_dotenv

load_dotenv()

GNEWS_API_URL = "https://gnews.io/api/v4/search"

# ---------------------------------------------------------
# NEWS CACHE CONFIGURATION
# ---------------------------------------------------------

NEWS_CACHE = {}
NEWS_CACHE_DURATION = 300  # 5 minutes
NEWS_CACHE_LOCK = Lock()

# Prevent duplicate requests for the same news query.
NEWS_REQUEST_LOCKS = {}
NEWS_REQUEST_LOCKS_GUARD = Lock()

def normalize_text(text):
    """Normalize text for duplicate detection."""

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def contains_keyword(text, keyword):
    """Check keyword as a complete word."""

    if not text or not keyword:
        return False

    pattern = rf"\b{re.escape(keyword.lower())}\b"

    return bool(
        re.search(pattern, text.lower())
    )


def is_relevant_article(article, coin_name):
    """
    Check whether an article is genuinely related
    to the requested cryptocurrency.
    """

    title = article.get("title", "")
    description = article.get("description", "")

    coin_data = {
        "bitcoin": ["bitcoin", "btc"],
        "ethereum": ["ethereum", "eth"],
        "solana": ["solana"],
        "ripple": ["ripple", "xrp"],
        "cardano": ["cardano", "ada"],
        "dogecoin": ["dogecoin", "doge"],
        "binancecoin": ["binance coin", "bnb"],
        "tether": ["tether", "usdt"],
        "usd-coin": ["usd coin", "usdc"],
        "tron": ["tron", "trx"],
        "avalanche-2": ["avalanche", "avax"],
        "chainlink": ["chainlink", "link"],
        "polygon": ["polygon", "matic"],
    }

    keywords = coin_data.get(
        coin_name.lower(),
        [coin_name.lower()]
    )

    # Strongest check: cryptocurrency in title
    for keyword in keywords:
        if contains_keyword(title, keyword):
            return True

    # Secondary check: coin appears at least twice
    combined_text = f"{title} {description}"

    for keyword in keywords:
        matches = re.findall(
            rf"\b{re.escape(keyword.lower())}\b",
            combined_text.lower()
        )

        if len(matches) >= 2:
            return True

    return False


def remove_duplicate_articles(articles):
    """Remove articles with duplicate headlines."""

    unique_articles = []
    seen_titles = set()

    for article in articles:

        title = article.get("title", "")
        normalized_title = normalize_text(title)

        if not normalized_title:
            continue

        if normalized_title in seen_titles:
            continue

        seen_titles.add(normalized_title)
        unique_articles.append(article)

    return unique_articles



def fetch_crypto_news(query, max_articles=10):
    """
    Fetch cryptocurrency news from GNews.

    Features:
    - Five-minute cache.
    - Prevents duplicate simultaneous requests.
    - Returns stale cached news if the provider fails.
    - Preserves the existing successful response structure.
    """

    api_key = os.getenv("GNEWS_API_KEY")

    if not api_key:
        return {
            "error": "GNEWS_API_KEY is not configured."
        }

    query = str(query).strip()

    if not query:
        return {
            "error": "News query cannot be empty."
        }

    try:
        max_articles = int(max_articles)

        if max_articles < 1:
            raise ValueError

    except (TypeError, ValueError):
        return {
            "error": "max_articles must be a positive integer."
        }

    cache_key = (
        query.lower(),
        max_articles
    )

    # Get a dedicated lock for this query.
    with NEWS_REQUEST_LOCKS_GUARD:
        request_lock = NEWS_REQUEST_LOCKS.setdefault(
            cache_key,
            Lock()
        )

    # Same queries wait; different queries can run independently.
    with request_lock:

        # Check cache again after acquiring the lock.
        now = time.time()

        with NEWS_CACHE_LOCK:
            cached = NEWS_CACHE.get(cache_key)

            if cached:
                cache_age = now - cached["timestamp"]

                if cache_age < NEWS_CACHE_DURATION:
                    cached_result = cached["data"].copy()
                    cached_result["articles"] = [
                        article.copy()
                        for article in cached["data"]["articles"]
                    ]

                    print(
                        f"[NEWS CACHE] HIT: {query} | "
                        f"Age: {cache_age:.2f}s"
                    )

                    return cached_result

        print(
            f"[NEWS CACHE] MISS: {query} | Fetching from GNews"
        )

        params = {
            "q": query,
            "lang": "en",
            "max": max_articles,
            "sortby": "publishedAt",
            "apikey": api_key
        }

        try:
            response = requests.get(
                GNEWS_API_URL,
                params=params,
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                raise ValueError("Invalid GNews response format.")

            raw_articles = []

            for article in data.get("articles", []):

                if not isinstance(article, dict):
                    continue

                source_data = article.get("source") or {}

                if not isinstance(source_data, dict):
                    source_data = {}

                raw_articles.append({
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "image": article.get("image", ""),
                    "published_at": article.get("publishedAt", ""),
                    "source": source_data.get("name", "")
                })

            # Filter relevant articles.
            coin_name = query.split()[0].lower()

            relevant_articles = [
                article
                for article in raw_articles
                if is_relevant_article(article, coin_name)
            ]

            # Remove duplicate headlines.
            unique_articles = remove_duplicate_articles(
                relevant_articles
            )

            result = {
                "status": "success",
                "query": query,
                "raw_count": len(raw_articles),
                "relevant_count": len(relevant_articles),
                "count": len(unique_articles),
                "articles": unique_articles
            }

            # Save successful response.
            with NEWS_CACHE_LOCK:
                NEWS_CACHE[cache_key] = {
                    "timestamp": time.time(),
                    "data": result
                }

            print(
                f"[NEWS CACHE] STORED: {query} | "
                f"Articles: {len(unique_articles)}"
            )

            return result

        except requests.exceptions.RequestException as e:

            print(
                f"[NEWS CACHE] API ERROR: {query} | {str(e)}"
            )

            # Use stale cached news if available.
            with NEWS_CACHE_LOCK:
                stale = NEWS_CACHE.get(cache_key)

                if stale:
                    stale_result = stale["data"].copy()
                    stale_result["articles"] = [
                        article.copy()
                        for article in stale["data"]["articles"]
                    ]

                    stale_result["cache_stale"] = True

                    print(
                        f"[NEWS CACHE] STALE DATA USED: {query}"
                    )

                    return stale_result

            return {
                "error": "Unable to fetch news.",
                "details": str(e)
            }

        except (ValueError, TypeError) as e:

            print(
                f"[NEWS CACHE] INVALID RESPONSE: {query} | {str(e)}"
            )

            return {
                "error": "Invalid response from GNews.",
                "details": str(e)
            }
