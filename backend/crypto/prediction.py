
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


# =========================================================
# FEATURE ENGINEERING
# =========================================================

FEATURE_COLUMNS = [
    "lag_1",
    "lag_2",
    "lag_3",
    "sma_7",
    "sma_14",
    "ema_7",
    "rsi",
    "macd",
    "signal",
]


def build_feature_frame(prices):
    """
    Build technical features while preserving the latest
    historical price row.

    Unlike the training dataset, this function does not
    remove the final row because its target is unavailable.
    """

    df = pd.DataFrame(prices).copy()

    if df.empty or "price" not in df.columns:
        return pd.DataFrame()

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df = df.dropna(subset=["price"]).reset_index(drop=True)

    # Previous prices
    df["lag_1"] = df["price"].shift(1)
    df["lag_2"] = df["price"].shift(2)
    df["lag_3"] = df["price"].shift(3)

    # Moving averages
    df["sma_7"] = df["price"].rolling(window=7).mean()
    df["sma_14"] = df["price"].rolling(window=14).mean()

    # Exponential moving average
    df["ema_7"] = df["price"].ewm(
        span=7,
        adjust=False
    ).mean()

    # RSI
    delta = df["price"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=14).mean()
    avg_loss = loss.rolling(window=14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df["rsi"] = 100 - (
        100 / (1 + rs)
    )

    # MACD
    ema_12 = df["price"].ewm(
        span=12,
        adjust=False
    ).mean()

    ema_26 = df["price"].ewm(
        span=26,
        adjust=False
    ).mean()

    df["macd"] = ema_12 - ema_26

    # MACD signal
    df["signal"] = df["macd"].ewm(
        span=9,
        adjust=False
    ).mean()

    return df


def prepare_features(prices):
    """
    Prepare supervised training data.

    Target = next day's actual price.

    The final historical row is excluded from training
    because its next-day target is not yet available.
    """

    df = build_feature_frame(prices)

    if df.empty:
        return df

    df["target"] = df["price"].shift(-1)

    # Remove incomplete training rows
    df = df.dropna(
        subset=FEATURE_COLUMNS + ["target"]
    ).reset_index(drop=True)

    return df


def get_features(df):
    return FEATURE_COLUMNS.copy()


# =========================================================
# MODEL CREATION
# =========================================================

def create_prediction_model():
    """
    Create Random Forest model.

    n_jobs=1 avoids repeated parallel-processing overhead
    during small, one-row recursive predictions.
    """

    return RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        max_depth=10,
        n_jobs=1
    )


# =========================================================
# NEXT-DAY PRICE PREDICTION
# =========================================================

def predict_next_price(prices):

    # Build features without dropping the latest actual price
    full_df = build_feature_frame(prices)

    if len(full_df) < 50:
        return {
            "error": "Not enough historical data for prediction"
        }

    # Create training data
    df = full_df.copy()

    df["target"] = df["price"].shift(-1)

    df = df.dropna(
        subset=FEATURE_COLUMNS + ["target"]
    ).reset_index(drop=True)

    if len(df) < 50:
        return {
            "error": "Not enough historical data for prediction"
        }

    X = df[FEATURE_COLUMNS]
    y = df["target"]

    # Train / Test Split
    split = int(len(df) * 0.8)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    if len(X_test) == 0:
        return {
            "error": "Not enough test data for model evaluation"
        }

    # Train Random Forest
    model = create_prediction_model()

    model.fit(X_train, y_train)

    # Model Evaluation
    test_predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        test_predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_test,
            test_predictions
        )
    )

    # MAPE
    actual_values = y_test.values

    nonzero_mask = actual_values != 0

    if np.any(nonzero_mask):
        mape = np.mean(
            np.abs(
                (
                    actual_values[nonzero_mask]
                    - test_predictions[nonzero_mask]
                )
                / actual_values[nonzero_mask]
            )
        ) * 100
    else:
        mape = 0.0

    # Directional Accuracy
    # Compare next-day price with the current day's price.
    current_test_prices = df["price"].iloc[split:].values

    actual_direction = np.sign(
        y_test.values - current_test_prices
    )

    predicted_direction = np.sign(
        test_predictions - current_test_prices
    )

    directional_accuracy = np.mean(
        actual_direction == predicted_direction
    ) * 100

    # Predict Next Price Using Latest Actual Features
    latest_row = full_df.dropna(
        subset=FEATURE_COLUMNS
    )

    if latest_row.empty:
        return {
            "error": "Unable to calculate the latest prediction features"
        }

    latest_features = latest_row[FEATURE_COLUMNS].iloc[[-1]]

    predicted_price = float(
        model.predict(latest_features)[0]
    )

    # Use the latest actual historical price
    current_price = float(
        full_df["price"].iloc[-1]
    )

    change_percent = (
        (predicted_price - current_price)
        / current_price
    ) * 100 if current_price != 0 else 0.0

    # Market Direction
    if change_percent > 1:
        direction = "Bullish"

    elif change_percent < -1:
        direction = "Bearish"

    else:
        direction = "Neutral"

    # Prediction Confidence
    error_score = max(
        0,
        100 - (mape * 10)
    )

    confidence_score = (
        (error_score * 0.60)
        + (directional_accuracy * 0.40)
    )

    confidence_score = min(
        100,
        max(0, confidence_score)
    )

    # Reliability
    if confidence_score >= 75:
        reliability = "High"

    elif confidence_score >= 55:
        reliability = "Moderate"

    else:
        reliability = "Low"

    # Prediction Range
    lower_bound = max(
        0,
        predicted_price - rmse
    )

    upper_bound = predicted_price + rmse

    # Final Response
    return {
        "current_price": round(
            current_price,
            2
        ),

        "predicted_price": round(
            predicted_price,
            2
        ),

        "expected_change_percent": round(
            float(change_percent),
            2
        ),

        "direction": direction,

        "confidence": {
            "score": round(
                float(confidence_score),
                2
            ),

            "reliability": reliability,

            "prediction_range": {
                "lower": round(
                    float(lower_bound),
                    2
                ),

                "upper": round(
                    float(upper_bound),
                    2
                )
            }
        },

        "model_performance": {
            "mae": round(
                float(mae),
                2
            ),

            "rmse": round(
                float(rmse),
                2
            ),

            "mape": round(
                float(mape),
                2
            ),

            "directional_accuracy": round(
                float(directional_accuracy),
                2
            )
        },

        "training_samples": len(X_train),

        "test_samples": len(X_test)
    }


# =========================================================
# HISTORICAL DATE HELPER
# =========================================================

def get_last_historical_date(prices):
    """
    Get the latest historical date from the timestamp field.

    CoinGecko normally provides timestamps in milliseconds.
    If timestamps are unavailable, fall back to today's date.
    """

    if prices and isinstance(prices[-1], dict):
        timestamp = prices[-1].get("timestamp")

        if timestamp is not None:
            try:
                timestamp = float(timestamp)

                if timestamp > 0:
                    if timestamp > 1_000_000_000_000:
                        date_value = pd.to_datetime(
                            timestamp,
                            unit="ms",
                            utc=True
                        )
                    else:
                        date_value = pd.to_datetime(
                            timestamp,
                            unit="s",
                            utc=True
                        )

                    return date_value.tz_convert(None).normalize()

            except (ValueError, TypeError, OverflowError):
                pass

    return pd.Timestamp.now().normalize()


# =========================================================
# NEXT YEAR / 365-DAY PREDICTION
# =========================================================


def predict_next_year(prices, days=365):

    try:
        days = int(days)
    except (ValueError, TypeError):
        return {
            "error": "Days must be a valid number"
        }

    if days < 1 or days > 365:
        return {
            "error": "Prediction days must be between 1 and 365"
        }

    # Preserve all actual historical prices
    full_df = build_feature_frame(prices)

    if len(full_df) < 50:
        return {
            "error": "Not enough historical data for prediction"
        }

    # Prepare training dataset
    df = full_df.copy()

    df["target"] = df["price"].shift(-1)

    df = df.dropna(
        subset=FEATURE_COLUMNS + ["target"]
    ).reset_index(drop=True)

    if len(df) < 50:
        return {
            "error": "Not enough historical data for prediction"
        }

    X = df[FEATURE_COLUMNS]
    y = df["target"]

    # Train Random Forest only once
    model = create_prediction_model()
    model.fit(X, y)

    # Keep every actual historical price
    historical_prices = (
        full_df["price"].astype(float).tolist()
    )

    current_price = float(historical_prices[-1])

    # Historical date
    last_date = get_last_historical_date(prices)

    # -------------------------------------------------
    # INITIALIZE INDICATORS ONCE
    # -------------------------------------------------

    price_series = pd.Series(historical_prices)

    # Moving averages
    sma_7 = float(
        price_series.tail(7).mean()
    )

    sma_14 = float(
        price_series.tail(14).mean()
    )

    # EMA values
    ema_7_series = price_series.ewm(
        span=7,
        adjust=False
    ).mean()

    ema_12_series = price_series.ewm(
        span=12,
        adjust=False
    ).mean()

    ema_26_series = price_series.ewm(
        span=26,
        adjust=False
    ).mean()

    ema_7 = float(ema_7_series.iloc[-1])
    ema_12 = float(ema_12_series.iloc[-1])
    ema_26 = float(ema_26_series.iloc[-1])

    # MACD and signal
    macd_series = ema_12_series - ema_26_series

    signal_series = macd_series.ewm(
        span=9,
        adjust=False
    ).mean()

    macd = float(macd_series.iloc[-1])
    signal = float(signal_series.iloc[-1])

    # RSI using the last 14 price changes
    recent_changes = np.diff(
        historical_prices[-15:]
    )

    gains = np.maximum(recent_changes, 0)
    losses = np.maximum(-recent_changes, 0)

    avg_gain = float(np.mean(gains))
    avg_loss = float(np.mean(losses))

    if avg_loss == 0:
        rsi = np.nan
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

    # Initial feature row represents the latest actual price
    current_features = pd.DataFrame(
        [[
            historical_prices[-2],
            historical_prices[-3],
            historical_prices[-4],
            sma_7,
            sma_14,
            ema_7,
            rsi,
            macd,
            signal
        ]],
        columns=FEATURE_COLUMNS
    )
    current_features = current_features.replace(
    [np.inf, -np.inf],
    np.nan
    )

    if current_features.isna().any().any():
        return {
             "error": "Invalid indicator values generated for prediction"
    }


    predictions = []

    # EMA smoothing factors
    alpha_7 = 2 / (7 + 1)
    alpha_12 = 2 / (12 + 1)
    alpha_26 = 2 / (26 + 1)
    alpha_signal = 2 / (9 + 1)

    # -------------------------------------------------
    # OPTIMIZED RECURSIVE PREDICTION
    # -------------------------------------------------

    for day in range(1, days + 1):

        # Predict using the current feature row
        predicted_price = float(
            model.predict(current_features)[0]
        )

        predicted_price = max(
            predicted_price,
            0.0
        )

        # Save forecast
        historical_prices.append(predicted_price)

        prediction_date = (
            last_date + pd.Timedelta(days=day)
        )

        predictions.append({
            "day": day,
            "date": prediction_date.strftime("%Y-%m-%d"),
            "predicted_price": round(
                predicted_price,
                2
            )
        })

        # -------------------------------------------------
        # UPDATE INDICATORS INCREMENTALLY
        # -------------------------------------------------

        # SMA
        sma_7 = float(
            np.mean(historical_prices[-7:])
        )

        sma_14 = float(
            np.mean(historical_prices[-14:])
        )

        # EMA
        ema_7 = (
            alpha_7 * predicted_price
            + (1 - alpha_7) * ema_7
        )

        ema_12 = (
            alpha_12 * predicted_price
            + (1 - alpha_12) * ema_12
        )

        ema_26 = (
            alpha_26 * predicted_price
            + (1 - alpha_26) * ema_26
        )

        # MACD
        macd = ema_12 - ema_26

        # MACD signal
        signal = (
            alpha_signal * macd
            + (1 - alpha_signal) * signal
        )

        # RSI: calculate using the latest 14 changes
        recent_changes = np.diff(
            historical_prices[-15:]
        )

        gains = np.maximum(recent_changes, 0)
        losses = np.maximum(-recent_changes, 0)

        avg_gain = float(np.mean(gains))
        avg_loss = float(np.mean(losses))

        if avg_loss == 0:
            rsi = 100.0 if avg_gain > 0 else 50.0
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

        # Latest historical values for lag features
        lag_1 = historical_prices[-2]
        lag_2 = historical_prices[-3]
        lag_3 = historical_prices[-4]

        # Prepare the next day's feature row
        current_features = pd.DataFrame(
            [[
                lag_1,
                lag_2,
                lag_3,
                sma_7,
                sma_14,
                ema_7,
                rsi,
                macd,
                signal
            ]],
            columns=FEATURE_COLUMNS
        )

        # Validate updated prediction features
        current_features = current_features.replace(
            [np.inf, -np.inf],
            np.nan
        )

        if current_features.isna().any().any():
           return {
                "error": f"Invalid indicator values generated on prediction day {day}"
            }

    # -------------------------------------------------
    # FINAL PREDICTION SUMMARY
    # -------------------------------------------------

    final_price = predictions[-1]["predicted_price"]

    expected_change = (
        (final_price - current_price)
        / current_price
    ) * 100 if current_price != 0 else 0.0

    if expected_change > 10:
        direction = "Strong Bullish"

    elif expected_change > 1:
        direction = "Bullish"

    elif expected_change < -10:
        direction = "Strong Bearish"

    elif expected_change < -1:
        direction = "Bearish"

    else:
        direction = "Neutral"

    return {
        "current_price": round(
            current_price,
            2
        ),

        "prediction_period_days": days,

        "final_predicted_price": round(
            final_price,
            2
        ),

        "expected_change_percent": round(
            float(expected_change),
            2
        ),

        "direction": direction,

        "predictions": predictions
    }
