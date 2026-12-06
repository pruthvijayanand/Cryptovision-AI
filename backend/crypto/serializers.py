from rest_framework import serializers

from .models import Watchlist,PriceAlert,Notification


class WatchlistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Watchlist
        fields = (
            "id",
            "coin_id",
            "coin_name",
            "symbol",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )

class PriceAlertSerializer(serializers.ModelSerializer):

    condition_display = serializers.CharField(
        source="get_condition_display",
        read_only=True
    )

    class Meta:
        model = PriceAlert

        fields = (
            "id",
            "coin_id",
            "coin_name",
            "symbol",
            "condition",
            "condition_display",
            "target_price",
            "is_active",
            "is_triggered",
            "triggered_at",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "condition_display",
            "is_triggered",
            "triggered_at",
            "created_at",
            "updated_at",
        )

    def validate_target_price(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                "Target price must be greater than 0."
            )

        return value

class NotificationSerializer(serializers.ModelSerializer):
    notification_type_display = serializers.CharField(
        source="get_notification_type_display",
        read_only=True
    )

    class Meta:
        model = Notification
        fields = (
            "id",
            "title",
            "message",
            "notification_type",
            "notification_type_display",
            "is_read",
            "related_alert",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "notification_type_display",
            "related_alert",
            "created_at",
            "updated_at",
        )