import numpy as np


def calculate_volatility(prices):
    """
    Calculate annualized historical volatility
    from daily prices.
    """

    if len(prices) < 2:
        return 0.0

    prices = np.array(prices, dtype=float)

    returns = np.diff(prices) / prices[:-1]

    volatility = np.std(returns) * np.sqrt(365) * 100

    return round(float(volatility), 2)


def calculate_risk_score(
    prices,
    indicators,
    sentiment_score=0.0
):
    """
    Calculate a cryptocurrency risk score from 0-100.

    Higher score = higher risk.
    """

    risk_score = 0
    reasons = []

    current_price = indicators["current_price"]
    sma_7 = indicators["sma_7"]
    ema_7 = indicators["ema_7"]
    rsi = indicators["rsi"]
    macd = indicators["macd"]
    signal = indicators["signal"]

    # -------------------------------------------------
    # 1. Market volatility
    # -------------------------------------------------

    volatility = calculate_volatility(prices)

    if volatility >= 80:
        risk_score += 30
        reasons.append(
            "Very high price volatility"
        )

    elif volatility >= 50:
        risk_score += 20
        reasons.append(
            "High price volatility"
        )

    elif volatility >= 30:
        risk_score += 10
        reasons.append(
            "Moderate price volatility"
        )

    else:
        reasons.append(
            "Low price volatility"
        )

    # -------------------------------------------------
    # 2. RSI
    # -------------------------------------------------

    if rsi >= 70:
        risk_score += 15
        reasons.append(
            "RSI indicates an overbought market"
        )

    elif rsi <= 30:
        risk_score += 15
        reasons.append(
            "RSI indicates an oversold market"
        )

    elif rsi >= 60 or rsi <= 40:
        risk_score += 5
        reasons.append(
            "RSI shows elevated market pressure"
        )

    else:
        reasons.append(
            "RSI is in a relatively neutral range"
        )

    # -------------------------------------------------
    # 3. MACD
    # -------------------------------------------------

    if macd < signal:
        risk_score += 15
        reasons.append(
            "MACD is below the signal line"
        )
    else:
        reasons.append(
            "MACD is above the signal line"
        )

    # -------------------------------------------------
    # 4. Price vs moving averages
    # -------------------------------------------------

    if current_price < sma_7 and current_price < ema_7:
        risk_score += 15
        reasons.append(
            "Price is below both SMA and EMA"
        )

    elif current_price < sma_7 or current_price < ema_7:
        risk_score += 8
        reasons.append(
            "Price is below one moving average"
        )

    else:
        reasons.append(
            "Price is above both SMA and EMA"
        )

    # -------------------------------------------------
    # 5. News sentiment
    # -------------------------------------------------

    if sentiment_score <= -0.5:
        risk_score += 20
        reasons.append(
            "Strongly negative market sentiment"
        )

    elif sentiment_score <= -0.2:
        risk_score += 15
        reasons.append(
            "Negative market sentiment"
        )

    elif sentiment_score < 0:
        risk_score += 8
        reasons.append(
            "Slightly negative market sentiment"
        )

    elif sentiment_score >= 0.5:
        reasons.append(
            "Strongly positive market sentiment"
        )

    elif sentiment_score > 0:
        reasons.append(
            "Positive market sentiment"
        )

    else:
        reasons.append(
            "Neutral market sentiment"
        )

    # -------------------------------------------------
    # Keep score within 0-100
    # -------------------------------------------------

    risk_score = min(100, max(0, risk_score))

    # -------------------------------------------------
    # Risk level
    # -------------------------------------------------

    if risk_score >= 75:
        risk_level = "Extreme"

    elif risk_score >= 50:
        risk_level = "High"

    elif risk_score >= 25:
        risk_level = "Moderate"

    else:
        risk_level = "Low"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "volatility": volatility,
        "sentiment_score": round(
            float(sentiment_score), 4
        ),
        "reasons": reasons
    }