from rest_framework import serializers

from .models import Portfolio, PortfolioHolding, PortfolioPerformance


class PortfolioHoldingSerializer(serializers.ModelSerializer):

    class Meta:
        model = PortfolioHolding

        fields = (
            "id",
            "coin_id",
            "coin_name",
            "symbol",
            "quantity",
            "buy_price",
            "buy_date",
            "created_at",
        )

        read_only_fields = (
            "id",
            "created_at",
        )


class PortfolioSerializer(serializers.ModelSerializer):

    holdings = PortfolioHoldingSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Portfolio

        fields = (
            "id",
            "name",
            "description",
            "holdings",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "holdings",
            "created_at",
            "updated_at",
        )

class PortfolioPerformanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioPerformance
        fields = (
            "id",
            "total_value",
            "total_invested",
            "profit_loss",
            "profit_loss_percentage",
            "recorded_at",
        )
        read_only_fields = fields