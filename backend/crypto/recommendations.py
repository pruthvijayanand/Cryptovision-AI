
def generate_recommendation(
    prediction,
    technical_signal
):
    """
    Combine ML price prediction and technical analysis
    into an explainable market recommendation.
    """

    # --------------------------------
    # Read Prediction Data
    # --------------------------------

    predicted_price = prediction["predicted_price"]
    current_price = prediction["current_price"]

    expected_change = prediction["expected_change_percent"]

    prediction_direction = prediction["direction"]

    prediction_confidence = prediction["confidence"]["score"]

    prediction_reliability = prediction["confidence"]["reliability"]

    # --------------------------------
    # Read Technical Signal
    # --------------------------------

    technical_result = technical_signal["signal"]
    technical_score = technical_signal["score"]
    technical_strength = technical_signal["strength"]
    technical_confidence = technical_signal["confidence"]

    reasons = []

    # --------------------------------
    # Recommendation Score
    # --------------------------------

    recommendation_score = 0

    # --------------------------------
    # Prediction Analysis
    # --------------------------------

    if expected_change > 1:
        recommendation_score += 2
        reasons.append(
            "The ML model predicts a positive price movement"
        )

    elif expected_change < -1:
        recommendation_score -= 2
        reasons.append(
            "The ML model predicts a negative price movement"
        )

    else:
        reasons.append(
            "The ML model predicts only a small price movement"
        )

    # --------------------------------
    # Technical Signal Analysis
    # --------------------------------

    if technical_result == "BUY":
        recommendation_score += 2
        reasons.append(
            "Technical indicators generate a BUY signal"
        )

    elif technical_result == "SELL":
        recommendation_score -= 2
        reasons.append(
            "Technical indicators generate a SELL signal"
        )

    else:
        reasons.append(
            "Technical indicators generate a HOLD signal"
        )

    # --------------------------------
    # Prediction Confidence
    # --------------------------------

    if prediction_confidence >= 75:

        if expected_change > 1:
            recommendation_score += 1

        elif expected_change < -1:
            recommendation_score -= 1

    # --------------------------------
    # Technical Confidence
    # --------------------------------

    if technical_confidence >= 75:

        if technical_result == "BUY":
            recommendation_score += 1

        elif technical_result == "SELL":
            recommendation_score -= 1

    # --------------------------------
    # Final Recommendation
    # --------------------------------

    if recommendation_score >= 4:
        recommendation = "STRONG BUY"

    elif recommendation_score >= 2:
        recommendation = "BUY"

    elif recommendation_score <= -4:
        recommendation = "STRONG SELL"

    elif recommendation_score <= -2:
        recommendation = "SELL"

    else:
        recommendation = "HOLD"

    # --------------------------------
    # Overall Confidence
    # --------------------------------

    overall_confidence = (
        prediction_confidence * 0.5
        + technical_confidence * 0.5
    )

    overall_confidence = round(
        min(100, max(0, overall_confidence)),
        2
    )

    # --------------------------------
    # Recommendation Strength
    # --------------------------------

    absolute_score = abs(recommendation_score)

    if absolute_score >= 5:
        strength = "Strong"

    elif absolute_score >= 3:
        strength = "Moderate"

    else:
        strength = "Weak"

    # --------------------------------
    # Final Explanation
    # --------------------------------

    if expected_change > 1:
        prediction_outlook = "bullish"

    elif expected_change < -1:
        prediction_outlook = "bearish"

    else:
        prediction_outlook = "neutral"

    if prediction_outlook == "bullish" and technical_result == "BUY":

        explanation = (
            "Both the ML prediction and technical indicators "
            "show a bullish outlook."
        )

    elif prediction_outlook == "bearish" and technical_result == "SELL":

        explanation = (
            "Both the ML prediction and technical indicators "
            "show a bearish outlook."
        )

    elif prediction_outlook == "bullish" and technical_result == "HOLD":

        explanation = (
            "The ML prediction is bullish, while technical "
            "indicators show a neutral HOLD signal."
        )

    elif prediction_outlook == "bearish" and technical_result == "HOLD":

        explanation = (
            "The ML prediction is bearish, while technical "
            "indicators show a neutral HOLD signal."
        )

    elif prediction_outlook == "bullish" and technical_result == "SELL":

        explanation = (
            "The ML prediction is bullish, but technical "
            "indicators show a bearish SELL signal."
        )

    elif prediction_outlook == "bearish" and technical_result == "BUY":

        explanation = (
            "The ML prediction is bearish, but technical "
            "indicators show a bullish BUY signal."
        )

    else:

        explanation = (
            "The ML prediction and technical indicators "
            "show limited or mixed market direction."
        )

    # --------------------------------
    # Final Response
    # --------------------------------

    return {
        "recommendation": recommendation,

        "score": recommendation_score,

        "strength": strength,

        "confidence": overall_confidence,

        "prediction": {
            "current_price": round(float(current_price), 2),
            "predicted_price": round(float(predicted_price), 2),
            "expected_change_percent": round(float(expected_change), 2),
            "direction": prediction_direction,
            "reliability": prediction_reliability
        },

        "technical_signal": {
            "signal": technical_result,
            "score": technical_score,
            "strength": technical_strength,
            "confidence": technical_confidence
        },

        "explanation": explanation,

        "reasons": reasons
    }
