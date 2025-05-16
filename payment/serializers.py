from rest_framework import serializers


class PaymentSerializer(serializers.Serializer):
    discount_code = serializers.CharField(
        max_length=25, required=False, allow_blank=True
    )


class PaymentCallbackSerializer(serializers.Serializer):
    order_id = serializers.CharField(required=True)
