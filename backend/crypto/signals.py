def generate_signal(indicators):
    """
    Generate a BUY / HOLD / SELL signal
    using technical indicators.
    """

    rsi = indicators["rsi"]
    macd = indicators["macd"]
    signal = indicators["signal"]
    current_price = indicators["current_price"]
    sma_7 = indicators["sma_7"]
    ema_7 = indicators["ema_7"]

    score = 0
    reasons = []

    # --------------------------------
    # RSI Analysis
    # --------------------------------

    if rsi < 30:
        score += 2
        reasons.append(
            "RSI indicates an oversold condition"
        )

    elif rsi < 50:
        score += 1
        reasons.append(
            "RSI shows mild bullish momentum"
        )

    elif rsi > 70:
        score -= 2
        reasons.append(
            "RSI indicates an overbought condition"
        )

    elif rsi > 50:
        score -= 1
        reasons.append(
            "RSI shows mild bearish momentum"
        )

    else:
        reasons.append(
            "RSI is in a neutral zone"
        )

    # --------------------------------
    # MACD Analysis
    # --------------------------------

    if macd > signal:
        score += 2
        reasons.append(
            "MACD is above the signal line"
        )
    else:
        score -= 2
        reasons.append(
            "MACD is below the signal line"
        )

    # --------------------------------
    # SMA Analysis
    # --------------------------------

    if current_price > sma_7:
        score += 1
        reasons.append(
            "Price is above the 7-day SMA"
        )
    else:
        score -= 1
        reasons.append(
            "Price is below the 7-day SMA"
        )

    # --------------------------------
    # EMA Analysis
    # --------------------------------

    if current_price > ema_7:
        score += 1
        reasons.append(
            "Price is above the 7-day EMA"
        )
    else:
        score -= 1
        reasons.append(
            "Price is below the 7-day EMA"
        )

    # --------------------------------
    # Final Signal
    # --------------------------------

    if score >= 3:
        signal_result = "BUY"

    elif score <= -3:
        signal_result = "SELL"

    else:
        signal_result = "HOLD"

    # --------------------------------
    # Signal Strength
    # --------------------------------

    absolute_score = abs(score)

    if absolute_score >= 5:
        strength = "Strong"

    elif absolute_score >= 3:
        strength = "Moderate"

    else:
        strength = "Weak"

    # --------------------------------
    # Confidence
    # --------------------------------

    confidence = min(
        100,
        round(
            (absolute_score / 6) * 100,
            2
        )
    )

    return {
        "signal": signal_result,
        "score": score,
        "strength": strength,
        "confidence": confidence,
        "reasons": reasons
    }