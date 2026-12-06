from django.conf import settings
from django.db import models


class Portfolio(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="portfolios"
    )

    name = models.CharField(
        max_length=100
    )

    description = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.name} - {self.user.username}"


class PortfolioHolding(models.Model):

    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name="holdings"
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

    quantity = models.DecimalField(
        max_digits=20,
        decimal_places=8
    )

    buy_price = models.DecimalField(
        max_digits=20,
        decimal_places=2
    )

    buy_date = models.DateField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.coin_name} - {self.quantity}"

class PortfolioPerformance(models.Model):
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name="performance_history"
    )

    total_value = models.DecimalField(
        max_digits=20,
        decimal_places=2
    )

    total_invested = models.DecimalField(
        max_digits=20,
        decimal_places=2
    )

    profit_loss = models.DecimalField(
        max_digits=20,
        decimal_places=2
    )

    profit_loss_percentage = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    recorded_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["recorded_at"]

    def __str__(self):
        return (
            f"{self.portfolio.name} - "
            f"{self.recorded_at} - "
            f"{self.total_value}"
        )