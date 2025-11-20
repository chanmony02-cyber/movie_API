from django.contrib import admin
from .models import Subscription, Payment, SubscriptionPlan


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'plan', 'payment_provider', 'is_active', 'start_date', 'end_date',
    )
    list_filter = (
        'plan__name', 'payment_provider', 'is_active', 'start_date', 'end_date',
    )
    search_fields = ('user__email', 'user__username', 'subscription_id')
    raw_id_fields = ('user',)
    date_hierarchy = 'start_date'
    ordering = ('-start_date',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('subscription', 'amount', 'payment_id', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('subscription__user__email', 'subscription__user__username', 'payment_id')
    raw_id_fields = ('subscription',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'interval', 'is_active', 'created_at')
    list_filter = ('interval', 'is_active')
    search_fields = ('name', 'stripe_price_id')
    ordering = ('-price', 'name')
