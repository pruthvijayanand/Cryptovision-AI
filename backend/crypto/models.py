from django.conf import settings
from django.db import models


class Watchlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="watchlist"
    )

    coin_id = models.CharField(max_length=100)
    coin_name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=20)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "coin_id"],
                name="unique_user_watchlist_coin"
            )
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.coin_name}"


class PriceAlert(models.Model):

    CONDITION_CHOICES = [
        ("PRICE_ABOVE", "Price Above"),
        ("PRICE_BELOW", "Price Below"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="price_alerts"
    )

    coin_id = models.CharField(
        max_length=100
    )

    coin_name = models.CharField(
        max_length=100
    )

    symbol = models.CharField(
        max_length=20
    )

    condition = models.CharField(
        max_length=20,
        choices=CONDITION_CHOICES
    )

    target_price = models.DecimalField(
        max_digits=20,
        decimal_places=2
    )

    is_active = models.BooleanField(
        default=True
    )

    is_triggered = models.BooleanField(
        default=False
    )

    triggered_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.coin_name} - "
            f"{self.condition} - "
            f"{self.target_price}"
        )

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ("PRICE_ALERT", "Price Alert"),
        ("SYSTEM", "System"),
        ("PORTFOLIO", "Portfolio"),
        ("AI", "AI"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES,
        default="SYSTEM"
    )

    is_read = models.BooleanField(
        default=False
    )

    related_alert = models.ForeignKey(
        "PriceAlert",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.title}"