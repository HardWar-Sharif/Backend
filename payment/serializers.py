from rest_framework import serializers

class PaymentCallbackSerializer(serializers.Serializer):
    order_id = serializers.CharField(required=True)
