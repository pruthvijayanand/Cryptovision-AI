import pandas as pd
import numpy as np


def calculate_indicators(prices):

    if len(prices) < 20:
        return {
            "error": "At least 20 price points are required"
        }

    df = pd.DataFrame(prices)

    df["price"] = pd.to_numeric(df["price"])

    # Simple Moving Average
    df["sma_7"] = df["price"].rolling(window=7).mean()

    # Exponential Moving Average
    df["ema_7"] = df["price"].ewm(span=7, adjust=False).mean()

    # RSI
    delta = df["price"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=14).mean()
    avg_loss = loss.rolling(window=14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df["rsi"] = 100 - (100 / (1 + rs))

    # MACD
    ema_12 = df["price"].ewm(span=12, adjust=False).mean()
    ema_26 = df["price"].ewm(span=26, adjust=False).mean()

    df["macd"] = ema_12 - ema_26

    df["signal"] = df["macd"].ewm(
        span=9,
        adjust=False
    ).mean()

    # Remove incomplete rows
    df = df.dropna()

    latest = df.iloc[-1]

    return {
        "current_price": float(latest["price"]),
        "sma_7": float(latest["sma_7"]),
        "ema_7": float(latest["ema_7"]),
        "rsi": float(latest["rsi"]),
        "macd": float(latest["macd"]),
        "signal": float(latest["signal"])
    }