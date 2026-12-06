from django.utils import timezone

from .models import PriceAlert, Notification

def trigger_price_alert(alert, current_price):
    """
    Mark a price alert as triggered
    and create a notification for the user.
    """

    if alert.is_triggered or not alert.is_active:
        return {
            "status": "skipped",
            "message": "Alert is already triggered or inactive.",
            "alert_id": alert.id,
        }

    alert.is_triggered = True
    alert.is_active = False
    alert.triggered_at = timezone.now()

    alert.save(
        update_fields=[
            "is_triggered",
            "is_active",
            "triggered_at",
            "updated_at",
        ]
    )

    notification = Notification.objects.create(
        user=alert.user,
        title="Price Alert Triggered",
        message=(
            f"{alert.coin_name} ({alert.symbol}) "
            f"reached your target price condition. "
            f"Current price: ${float(current_price):,.2f}. "
            f"Target price: ${float(alert.target_price):,.2f}."
        ),
        notification_type="PRICE_ALERT",
        related_alert=alert,
    )

    return {
        "status": "success",
        "message": "Price alert triggered successfully.",
        "alert_id": alert.id,
        "coin_id": alert.coin_id,
        "coin_name": alert.coin_name,
        "symbol": alert.symbol,
        "condition": alert.condition,
        "target_price": float(alert.target_price),
        "current_price": float(current_price),
        "triggered_at": alert.triggered_at.isoformat(),
        "notification_id": notification.id,
    }