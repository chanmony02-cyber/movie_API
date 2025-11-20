from rest_framework import serializers
from .models import Subscription, Payment, SubscriptionPlan
from movie_api.authentication.serializers import UserSerializer


class SubscriptionPlanInlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = ('id', 'name', 'price', 'interval')


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = SubscriptionPlanInlineSerializer(read_only=True)
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=SubscriptionPlan.objects.filter(is_active=True),
        source='plan',
        write_only=True,
        required=False,
    )

    class Meta:
        model = Subscription
        fields = ('id', 'user', 'plan', 'plan_id', 'payment_provider', 'subscription_id', 'is_active', 'start_date', 'end_date')
        read_only_fields = ('user', 'subscription_id', 'is_active')

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('subscription', 'payment_id', 'status')


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = (
            'id', 'name', 'price', 'interval', 'description', 'stripe_price_id', 'is_active', 'created_at', 'updated_at',
        )
        read_only_fields = ('created_at', 'updated_at')
