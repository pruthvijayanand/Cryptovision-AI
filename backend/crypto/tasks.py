from celery import shared_task

from .models import PriceAlert
from .services import get_live_crypto_prices
from .alerts import check_alert_condition
from .alert_trigger import trigger_price_alert

@shared_task
def check_price_alerts():
    """
    Check all active and untriggered price alerts
    against current cryptocurrency prices.
    """

    alerts = PriceAlert.objects.filter(
        is_active=True,
        is_triggered=False
    )

    if not alerts.exists():
        return {
            "status": "success",
            "message": "No active price alerts to check.",
            "checked": 0,
            "triggered": 0,
            "triggered_alerts": []
        }

    coin_ids = list(
        alerts.values_list(
            "coin_id",
            flat=True
        ).distinct()
    )

    live_price_result = get_live_crypto_prices(
        coin_ids
    )

    if live_price_result.get("status") != "success":
        return {
            "status": "error",
            "message": "Unable to fetch live crypto prices.",
            "details": live_price_result.get("details")
        }

    live_prices = live_price_result.get(
        "data",
        {}
    )

    checked_count = 0
    triggered_count = 0
    triggered_alerts = []

    for alert in alerts:

        market_data = live_prices.get(
            alert.coin_id
        )

        if not market_data:
            continue

        current_price = market_data.get(
            "current_price"
        )

        if current_price is None:
            continue

        condition_result = check_alert_condition(
            alert.condition,
            current_price,
            alert.target_price
        )

        checked_count += 1

        if condition_result.get("triggered"):

            trigger_result = trigger_price_alert(
                alert,
                current_price
            )

            if trigger_result.get("status") == "success":

                triggered_count += 1

                triggered_alerts.append({
                    "alert_id": alert.id,
                    "coin_id": alert.coin_id,
                    "coin_name": alert.coin_name,
                    "symbol": alert.symbol,
                    "condition": alert.condition,
                    "current_price": current_price,
                    "target_price": float(
                        alert.target_price
                    ),
                    "triggered_at": trigger_result.get(
                        "triggered_at"
                    )
                })

    return {
        "status": "success",
        "checked": checked_count,
        "triggered": triggered_count,
        "triggered_alerts": triggered_alerts
    }